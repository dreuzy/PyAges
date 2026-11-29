// Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
// Contributor: Jean-Raynald de Dreuzy
// SPDX-License-Identifier: CECILL-2.1

using Xunit;
using YamlDotNet.Serialization;
using YamlDotNet.Serialization.NamingConventions;

namespace TracerLpmRunner.Tests;

public sealed class RunnerCoreTests
{
    [Fact]
    public void BatchContinuesAfterOneCaseThrows()
    {
        var visited = new List<int>();

        var results = BatchExecution.Execute(
            new[] { 1, 2, 3 },
            value =>
            {
                visited.Add(value);
                if (value == 2) throw new InvalidOperationException("case failed");
                return $"success:{value}";
            },
            (value, exception, _, _) => $"failure:{value}:{exception.Message}");

        Assert.Equal(new[] { 1, 2, 3 }, visited);
        Assert.Equal(
            new[] { "success:1", "failure:2:case failed", "success:3" },
            results);
    }

    [Fact]
    public void ErrorsHaveStableStructuredCodes()
    {
        var timeout = ExecutionErrors.FromException(new TimeoutException("too slow"));
        var invalid = ExecutionErrors.FromException(
            new InvalidDataException("bad case"));

        Assert.Equal("timeout", timeout.Code);
        Assert.Equal(typeof(TimeoutException).FullName, timeout.ExceptionType);
        Assert.Equal("too slow", timeout.Message);
        Assert.Equal("invalid_case_configuration", invalid.Code);
        Assert.Contains("bad case", invalid.Details);
    }

    [Fact]
    public void MissingTolerancesLeaveACompletedCaseNotQualified()
    {
        var assessment = OutputEvaluator.Assess(
            CaseWithReferences(), ActualPoints(), ActualPoints(), "A", "B", null);

        Assert.Equal(RunStatuses.Success, assessment.Status);
        Assert.Equal(
            QualificationStatuses.NotQualified,
            assessment.Qualification.Status);
        Assert.Equal(
            "comparison_tolerances_not_configured",
            assessment.Qualification.Reason);
        Assert.Null(assessment.Qualification.NumericalComparison);
    }

    [Fact]
    public void AbsoluteAndRelativeTolerancesUseTheConfiguredCombinedBudget()
    {
        var tolerances = new ComparisonToleranceDefinition
        {
            TracerlpmAbsolute = 0.1,
            TracerlpmRelative = 0.01
        };
        var passing = new[]
        {
            new SeriesPoint { Index = 0, X = 0.05, Y = 101.0 }
        };
        var failing = new[]
        {
            new SeriesPoint { Index = 0, X = 0.11, Y = 101.2 }
        };

        var pass = OutputEvaluator.Assess(
            CaseWithReferences(), passing, passing, "A", "B", tolerances);
        var fail = OutputEvaluator.Assess(
            CaseWithReferences(), failing, failing, "A", "B", tolerances);

        Assert.Equal(RunStatuses.Success, pass.Status);
        Assert.Equal(QualificationStatuses.Qualified, pass.Qualification.Status);
        Assert.Equal(OutputEvaluator.ComparisonRule, pass.Qualification.Tolerances!.Rule);
        Assert.Equal(RunStatuses.InvalidOutput, fail.Status);
        Assert.Equal("numerical_comparison_failed", fail.Qualification.Reason);
        Assert.False(fail.Qualification.NumericalComparison!.Matches);
        Assert.Equal("x", fail.Qualification.NumericalComparison.Model1.FirstFailure!.Coordinate);
    }

    [Fact]
    public void ExactHashCheckRemainsOptionalAndCanInvalidateOutput()
    {
        var caseWithoutHashes = CaseWithReferences();
        var caseWithHash = caseWithoutHashes with { ExpectedModel1Sha256 = "EXPECTED" };
        var tolerances = new ComparisonToleranceDefinition
        {
            TracerlpmAbsolute = 0.0,
            TracerlpmRelative = 0.0
        };

        var optional = OutputEvaluator.Assess(
            caseWithoutHashes, ActualPoints(), ActualPoints(), "ACTUAL", "B", tolerances);
        var mismatch = OutputEvaluator.Assess(
            caseWithHash, ActualPoints(), ActualPoints(), "ACTUAL", "B", tolerances);

        Assert.False(optional.ExactHashComparison.Enabled);
        Assert.Null(optional.ExactHashComparison.Matches);
        Assert.Equal(RunStatuses.Success, optional.Status);
        Assert.True(mismatch.ExactHashComparison.Enabled);
        Assert.False(mismatch.ExactHashComparison.Matches);
        Assert.Equal(RunStatuses.InvalidOutput, mismatch.Status);
        Assert.Equal("exact_hash_mismatch", mismatch.Qualification.Reason);
    }

    [Fact]
    public void InvalidToleranceConfigurationIsRejectedWithoutInventingFallbacks()
    {
        var invalid = new ComparisonToleranceDefinition
        {
            TracerlpmAbsolute = -1.0,
            TracerlpmRelative = 0.01
        };

        var exception = Assert.Throws<InvalidDataException>(
            () => OutputEvaluator.ValidateToleranceConfiguration(invalid));

        Assert.Contains("tracerlpm_absolute", exception.Message);
    }

    [Fact]
    public void ExplicitToleranceYamlMapsToTheRunnerConfiguration()
    {
        const string yaml = """
            comparison:
              tracerlpm_absolute: 0.25
              tracerlpm_relative: 0.01
            """;
        var configuration = new DeserializerBuilder()
            .WithNamingConvention(UnderscoredNamingConvention.Instance)
            .Build()
            .Deserialize<ToleranceConfigurationFile>(yaml);

        Assert.Equal(0.25, configuration.Comparison!.TracerlpmAbsolute);
        Assert.Equal(0.01, configuration.Comparison.TracerlpmRelative);
    }

    [Fact]
    public void ManifestSeparatesAllOutcomeCategories()
    {
        var results = new[]
        {
            Result("ok", RunStatuses.Success, QualificationStatuses.Qualified),
            Result("error", RunStatuses.TechnicalFailure, QualificationStatuses.NotQualified),
            Result("invalid", RunStatuses.InvalidOutput, QualificationStatuses.NotQualified)
        };

        var manifest = BatchManifestBuilder.Build(
            "manifest", DateTimeOffset.Parse("2026-11-28T12:00:00+01:00"), results);

        Assert.Equal("completed_with_failures", manifest.Status);
        Assert.Equal(3, manifest.Counts.Total);
        Assert.Equal(1, manifest.Counts.Success);
        Assert.Equal(1, manifest.Counts.TechnicalFailure);
        Assert.Equal(1, manifest.Counts.InvalidOutput);
        Assert.Equal(1, manifest.Counts.Qualified);
        Assert.Equal(2, manifest.Counts.NotQualified);
        Assert.Equal(
            new[] { RunStatuses.Success, RunStatuses.TechnicalFailure, RunStatuses.InvalidOutput },
            manifest.Cases.Select(item => item.Status));
    }

    private static CaseDefinition CaseWithReferences() => new()
    {
        CaseId = "case",
        Sample = "sample",
        Model1 = "PFM",
        Model2 = "PFM",
        XAxis = "x",
        YAxis = "y",
        ExpectedModel1Points =
        [
            new ExpectedSeriesPoint { X = 0.0, Y = 100.0 }
        ],
        ExpectedModel2Points =
        [
            new ExpectedSeriesPoint { X = 0.0, Y = 100.0 }
        ]
    };

    private static IReadOnlyList<SeriesPoint> ActualPoints() =>
    [
        new SeriesPoint { Index = 0, X = 0.0, Y = 100.0 }
    ];

    private static RunResult Result(
        string caseId,
        string status,
        string qualificationStatus) => new()
        {
            Status = status,
            Qualification = new QualificationResult
            {
                Status = qualificationStatus,
                Reason = qualificationStatus
            },
            ExactHashComparison = new ExactHashComparisonResult { Enabled = false },
            CaseId = caseId,
            RunId = $"run-{caseId}",
            StartedAt = DateTimeOffset.Parse("2026-11-28T12:00:00+01:00"),
            DurationSeconds = 1.0,
            WorkbookSha256 = "workbook",
            XllSha256 = "xll",
            Sample = "sample",
            Model1 = "PFM",
            Model2 = "PFM",
            XAxis = "x",
            YAxis = "y",
            Model1PointCount = 0,
            Model2PointCount = 0,
            Model1Points = Array.Empty<SeriesPoint>(),
            Model2Points = Array.Empty<SeriesPoint>(),
            ModelAges = Array.Empty<double>()
        };
}
