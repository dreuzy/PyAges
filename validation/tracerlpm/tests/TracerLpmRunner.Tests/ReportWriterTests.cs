// Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
// Contributor: Jean-Raynald de Dreuzy
// SPDX-License-Identifier: CECILL-2.1

using System.Text.Json;
using Xunit;

namespace TracerLpmRunner.Tests;

public sealed class ReportWriterTests
{
    [Fact]
    public void WritesStructuredCaseResultsAndBatchManifestWithoutExcel()
    {
        var outputRoot = Path.Combine(
            Path.GetTempPath(), "tracerlpm-report-tests", Guid.NewGuid().ToString("N"));
        var results = new[]
        {
            Result("qualified", RunStatuses.Success, QualificationStatuses.Qualified),
            Result(
                "failed",
                RunStatuses.TechnicalFailure,
                QualificationStatuses.NotQualified,
                new ExecutionError
                {
                    Code = "timeout",
                    ExceptionType = typeof(TimeoutException).FullName!,
                    Message = "Excel timed out",
                    HResult = 1,
                    Details = "test failure"
                }),
            Result("invalid", RunStatuses.InvalidOutput, QualificationStatuses.NotQualified)
        };

        try
        {
            foreach (var result in results)
                ReportWriter.WriteCaseReports(outputRoot, result);
            ReportWriter.WriteBatchReports(
                outputRoot,
                results,
                DateTimeOffset.Parse("2026-11-28T12:00:00+01:00"),
                "integration-test");

            var casePath = Path.Combine(outputRoot, "run-failed.json");
            var seriesPath = Path.Combine(outputRoot, "run-qualified-series.csv");
            var reportPath = Path.Combine(outputRoot, "simulation-report-integration-test.json");
            var reportCsvPath = Path.Combine(outputRoot, "simulation-report-integration-test.csv");
            var reportMarkdownPath = Path.Combine(outputRoot, "simulation-report-integration-test.md");
            var manifestPath = Path.Combine(outputRoot, "simulation-manifest-integration-test.json");

            Assert.True(File.Exists(casePath));
            Assert.True(File.Exists(seriesPath));
            Assert.True(File.Exists(reportPath));
            Assert.True(File.Exists(reportCsvPath));
            Assert.True(File.Exists(reportMarkdownPath));
            Assert.True(File.Exists(manifestPath));

            using var caseJson = JsonDocument.Parse(File.ReadAllText(casePath));
            Assert.Equal("failed", caseJson.RootElement.GetProperty("caseId").GetString());
            Assert.Equal(
                RunStatuses.TechnicalFailure,
                caseJson.RootElement.GetProperty("status").GetString());
            Assert.Equal(
                "timeout",
                caseJson.RootElement.GetProperty("error").GetProperty("code").GetString());
            Assert.Equal(
                QualificationStatuses.NotQualified,
                caseJson.RootElement.GetProperty("qualification").GetProperty("status").GetString());

            using var reportJson = JsonDocument.Parse(File.ReadAllText(reportPath));
            Assert.Equal(3, reportJson.RootElement.GetArrayLength());

            using var manifestJson = JsonDocument.Parse(File.ReadAllText(manifestPath));
            var manifest = manifestJson.RootElement;
            Assert.Equal("completed_with_failures", manifest.GetProperty("status").GetString());
            Assert.Equal(3, manifest.GetProperty("counts").GetProperty("total").GetInt32());
            Assert.Equal(1, manifest.GetProperty("counts").GetProperty("success").GetInt32());
            Assert.Equal(
                1,
                manifest.GetProperty("counts").GetProperty("technicalFailure").GetInt32());
            Assert.Equal(1, manifest.GetProperty("counts").GetProperty("invalidOutput").GetInt32());
            Assert.Equal(
                "run-failed.json",
                manifest.GetProperty("cases")[1].GetProperty("resultJson").GetString());

            var seriesCsv = File.ReadAllText(seriesPath);
            Assert.Contains("qualified,PFM,0,1.25,2.5", seriesCsv);
        }
        finally
        {
            if (Directory.Exists(outputRoot)) Directory.Delete(outputRoot, recursive: true);
        }
    }

    private static RunResult Result(
        string caseId,
        string status,
        string qualificationStatus,
        ExecutionError? error = null) => new()
        {
            Status = status,
            Qualification = new QualificationResult
            {
                Status = qualificationStatus,
                Reason = qualificationStatus
            },
            ExactHashComparison = new ExactHashComparisonResult { Enabled = false },
            Error = error,
            CaseId = caseId,
            RunId = $"run-{caseId}",
            StartedAt = DateTimeOffset.Parse("2026-11-28T12:00:00+01:00"),
            DurationSeconds = 1.5,
            WorkbookSha256 = "workbook",
            XllSha256 = "xll",
            Sample = "sample",
            Model1 = "PFM",
            Model2 = "EMM",
            XAxis = "age",
            YAxis = "concentration",
            Model1PointCount = 1,
            Model2PointCount = 1,
            Model1Sha256 = "model1",
            Model2Sha256 = "model2",
            Model1Points =
            [
                new SeriesPoint { Index = 0, X = 1.25, Y = 2.5 }
            ],
            Model2Points =
            [
                new SeriesPoint { Index = 0, X = 3.75, Y = 5.0 }
            ],
            ModelAges = Array.Empty<double>()
        };
}
