// Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
// Contributor: Jean-Raynald de Dreuzy
// SPDX-License-Identifier: CECILL-2.1

using System.Diagnostics;
using System.Runtime.InteropServices;

namespace TracerLpmRunner;

public static class RunStatuses
{
    public const string Success = "success";
    public const string TechnicalFailure = "technical_failure";
    public const string InvalidOutput = "invalid_output";
}

public static class QualificationStatuses
{
    public const string Qualified = "qualified";
    public const string NotQualified = "not_qualified";
}

public static class BatchExecution
{
    public static IReadOnlyList<TResult> Execute<TDefinition, TResult>(
        IEnumerable<TDefinition> definitions,
        Func<TDefinition, TResult> execute,
        Func<TDefinition, Exception, DateTimeOffset, TimeSpan, TResult> createFailure,
        Action<TResult>? publish = null)
    {
        var results = new List<TResult>();
        foreach (var definition in definitions)
        {
            var startedAt = DateTimeOffset.Now;
            var stopwatch = Stopwatch.StartNew();
            TResult result;
            try
            {
                result = execute(definition);
            }
            catch (Exception exception)
            {
                stopwatch.Stop();
                result = createFailure(definition, exception, startedAt, stopwatch.Elapsed);
            }

            results.Add(result);
            publish?.Invoke(result);
        }
        return results;
    }
}

public static class OutputEvaluator
{
    public const string ComparisonRule =
        "absolute_difference <= absolute_tolerance + relative_tolerance * abs(expected)";

    public static void ValidateToleranceConfiguration(ComparisonToleranceDefinition? definition)
    {
        ValidateTolerance(definition?.TracerlpmAbsolute, "comparison.tracerlpm_absolute");
        ValidateTolerance(definition?.TracerlpmRelative, "comparison.tracerlpm_relative");
    }

    public static void ValidateExpectedSeries(CaseDefinition definition)
    {
        var hasModel1 = definition.ExpectedModel1Points is not null;
        var hasModel2 = definition.ExpectedModel2Points is not null;
        if (hasModel1 != hasModel2)
            throw new InvalidDataException(
                $"Les deux séries numériques attendues sont requises pour {definition.CaseId}.");
        if (!hasModel1) return;
        if (definition.ExpectedModel1Points!.Length == 0 ||
            definition.ExpectedModel2Points!.Length == 0)
            throw new InvalidDataException(
                $"Une série numérique attendue est vide pour {definition.CaseId}.");
        if (definition.ExpectedModel1Points.Concat(definition.ExpectedModel2Points)
            .Any(point => !double.IsFinite(point.X) || !double.IsFinite(point.Y)))
            throw new InvalidDataException(
                $"Une série numérique attendue contient une valeur non finie pour {definition.CaseId}.");
    }

    public static OutputAssessment Assess(
        CaseDefinition definition,
        IReadOnlyList<SeriesPoint> model1Points,
        IReadOnlyList<SeriesPoint> model2Points,
        string model1Sha256,
        string model2Sha256,
        ComparisonToleranceDefinition? toleranceDefinition)
    {
        ValidateToleranceConfiguration(toleranceDefinition);
        ValidateExpectedSeries(definition);

        var exactHashComparison = CompareHashes(
            model1Sha256,
            model2Sha256,
            definition.ExpectedModel1Sha256,
            definition.ExpectedModel2Sha256);
        var outputIsFinite = model1Points.Count > 0 && model2Points.Count > 0 &&
            model1Points.Concat(model2Points)
                .All(point => double.IsFinite(point.X) && double.IsFinite(point.Y));

        var tolerances = ResolveTolerances(toleranceDefinition);
        NumericalComparisonResult? numericalComparison = null;
        if (tolerances is not null && definition.ExpectedModel1Points is not null)
        {
            var model1 = CompareSeries(
                model1Points, definition.ExpectedModel1Points, tolerances);
            var model2 = CompareSeries(
                model2Points, definition.ExpectedModel2Points!, tolerances);
            numericalComparison = new NumericalComparisonResult
            {
                Matches = model1.Matches && model2.Matches,
                Model1 = model1,
                Model2 = model2
            };
        }

        string status;
        string qualificationStatus;
        string reason;
        if (!outputIsFinite)
        {
            status = RunStatuses.InvalidOutput;
            qualificationStatus = QualificationStatuses.NotQualified;
            reason = "empty_or_non_finite_output";
        }
        else if (exactHashComparison.Matches is false)
        {
            status = RunStatuses.InvalidOutput;
            qualificationStatus = QualificationStatuses.NotQualified;
            reason = "exact_hash_mismatch";
        }
        else if (tolerances is null)
        {
            status = RunStatuses.Success;
            qualificationStatus = QualificationStatuses.NotQualified;
            reason = ToleranceReason(toleranceDefinition);
        }
        else if (definition.ExpectedModel1Points is null)
        {
            status = RunStatuses.Success;
            qualificationStatus = QualificationStatuses.NotQualified;
            reason = "reference_values_not_configured";
        }
        else if (numericalComparison?.Matches is false)
        {
            status = RunStatuses.InvalidOutput;
            qualificationStatus = QualificationStatuses.NotQualified;
            reason = "numerical_comparison_failed";
        }
        else
        {
            status = RunStatuses.Success;
            qualificationStatus = QualificationStatuses.Qualified;
            reason = "numerical_comparison_passed";
        }

        return new OutputAssessment
        {
            Status = status,
            ExactHashComparison = exactHashComparison,
            Qualification = new QualificationResult
            {
                Status = qualificationStatus,
                Reason = reason,
                Tolerances = tolerances,
                NumericalComparison = numericalComparison
            }
        };
    }

    private static void ValidateTolerance(double? value, string name)
    {
        if (value is not null && (!double.IsFinite(value.Value) || value.Value < 0.0))
            throw new InvalidDataException($"{name} doit être une valeur finie positive ou nulle.");
    }

    private static ComparisonTolerances? ResolveTolerances(
        ComparisonToleranceDefinition? definition)
    {
        if (definition?.TracerlpmAbsolute is null || definition.TracerlpmRelative is null)
            return null;
        return new ComparisonTolerances
        {
            Absolute = definition.TracerlpmAbsolute.Value,
            Relative = definition.TracerlpmRelative.Value,
            Rule = ComparisonRule
        };
    }

    private static string ToleranceReason(ComparisonToleranceDefinition? definition)
    {
        if (definition is null ||
            definition.TracerlpmAbsolute is null && definition.TracerlpmRelative is null)
            return "comparison_tolerances_not_configured";
        return "comparison_tolerances_incomplete";
    }

    private static ExactHashComparisonResult CompareHashes(
        string model1Actual,
        string model2Actual,
        string? model1Expected,
        string? model2Expected)
    {
        var model1Enabled = !string.IsNullOrWhiteSpace(model1Expected);
        var model2Enabled = !string.IsNullOrWhiteSpace(model2Expected);
        var model1Matches = model1Enabled
            ? string.Equals(model1Actual, model1Expected, StringComparison.OrdinalIgnoreCase)
            : (bool?)null;
        var model2Matches = model2Enabled
            ? string.Equals(model2Actual, model2Expected, StringComparison.OrdinalIgnoreCase)
            : (bool?)null;
        var enabled = model1Enabled || model2Enabled;
        return new ExactHashComparisonResult
        {
            Enabled = enabled,
            Model1Matches = model1Matches,
            Model2Matches = model2Matches,
            Matches = enabled
                ? model1Matches is not false && model2Matches is not false
                : null
        };
    }

    private static SeriesComparisonResult CompareSeries(
        IReadOnlyList<SeriesPoint> actual,
        IReadOnlyList<ExpectedSeriesPoint> expected,
        ComparisonTolerances tolerances)
    {
        var sharedCount = Math.Min(actual.Count, expected.Count);
        var failedValueCount = 2 * Math.Abs(actual.Count - expected.Count);
        var maximumAbsoluteDifference = 0.0;
        double? maximumRelativeDifference = null;
        ComparisonFailure? firstFailure = null;

        for (var index = 0; index < sharedCount; index++)
        {
            CompareValue(index, "x", expected[index].X, actual[index].X);
            CompareValue(index, "y", expected[index].Y, actual[index].Y);
        }

        return new SeriesComparisonResult
        {
            Matches = actual.Count == expected.Count && failedValueCount == 0,
            ActualPointCount = actual.Count,
            ExpectedPointCount = expected.Count,
            ComparedValueCount = 2 * sharedCount,
            FailedValueCount = failedValueCount,
            MaximumAbsoluteDifference = sharedCount == 0 ? null : maximumAbsoluteDifference,
            MaximumRelativeDifference = maximumRelativeDifference,
            FirstFailure = firstFailure
        };

        void CompareValue(int pointIndex, string coordinate, double expectedValue, double actualValue)
        {
            var absoluteDifference = Math.Abs(actualValue - expectedValue);
            var allowedDifference = tolerances.Absolute +
                tolerances.Relative * Math.Abs(expectedValue);
            maximumAbsoluteDifference = Math.Max(maximumAbsoluteDifference, absoluteDifference);
            if (expectedValue != 0.0)
            {
                var relativeDifference = absoluteDifference / Math.Abs(expectedValue);
                maximumRelativeDifference = maximumRelativeDifference is null
                    ? relativeDifference
                    : Math.Max(maximumRelativeDifference.Value, relativeDifference);
            }
            if (absoluteDifference <= allowedDifference) return;
            failedValueCount++;
            firstFailure ??= new ComparisonFailure
            {
                PointIndex = pointIndex,
                Coordinate = coordinate,
                Expected = expectedValue,
                Actual = actualValue,
                AbsoluteDifference = absoluteDifference,
                AllowedDifference = allowedDifference
            };
        }
    }
}

public static class BatchManifestBuilder
{
    public static BatchManifest Build(
        string manifestId,
        DateTimeOffset generatedAt,
        IReadOnlyList<RunResult> results)
    {
        var success = results.Count(result => result.Status == RunStatuses.Success);
        var technicalFailure = results.Count(
            result => result.Status == RunStatuses.TechnicalFailure);
        var invalidOutput = results.Count(result => result.Status == RunStatuses.InvalidOutput);
        var qualified = results.Count(
            result => result.Qualification.Status == QualificationStatuses.Qualified);
        var notQualified = results.Count - qualified;
        var status = technicalFailure > 0 || invalidOutput > 0
            ? "completed_with_failures"
            : notQualified > 0 ? QualificationStatuses.NotQualified : QualificationStatuses.Qualified;

        return new BatchManifest
        {
            SchemaVersion = 1,
            ManifestId = manifestId,
            GeneratedAt = generatedAt,
            Status = status,
            Counts = new BatchCounts
            {
                Total = results.Count,
                Success = success,
                TechnicalFailure = technicalFailure,
                InvalidOutput = invalidOutput,
                Qualified = qualified,
                NotQualified = notQualified
            },
            Cases = results.Select(result => new BatchManifestCase
            {
                CaseId = result.CaseId,
                RunId = result.RunId,
                Status = result.Status,
                QualificationStatus = result.Qualification.Status,
                QualificationReason = result.Qualification.Reason,
                ErrorCode = result.Error?.Code,
                ResultJson = $"{result.RunId}.json",
                SeriesCsv = $"{result.RunId}-series.csv"
            }).ToArray()
        };
    }
}

public static class ExecutionErrors
{
    public static ExecutionError FromException(Exception exception)
    {
        var code = exception switch
        {
            TimeoutException => "timeout",
            InvalidDataException => "invalid_case_configuration",
            IOException => "io_error",
            _ when exception.Message.Contains("macro", StringComparison.OrdinalIgnoreCase) =>
                "macro_error",
            _ when ContainsComException(exception) => "excel_error",
            _ => "runner_error"
        };
        return new ExecutionError
        {
            Code = code,
            ExceptionType = exception.GetType().FullName ?? exception.GetType().Name,
            Message = exception.Message,
            HResult = exception.HResult,
            Details = exception.ToString()
        };
    }

    private static bool ContainsComException(Exception exception)
    {
        for (Exception? current = exception; current is not null; current = current.InnerException)
            if (current is COMException) return true;
        return false;
    }
}
