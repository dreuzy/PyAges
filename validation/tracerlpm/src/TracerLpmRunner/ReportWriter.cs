// Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
// Contributor: Jean-Raynald de Dreuzy
// SPDX-License-Identifier: CECILL-2.1

using System.Globalization;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace TracerLpmRunner;

public static class ReportWriter
{
    private static readonly JsonSerializerOptions Json = new()
    {
        PropertyNameCaseInsensitive = true,
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        NumberHandling = JsonNumberHandling.AllowNamedFloatingPointLiterals,
        WriteIndented = true
    };

    public static void WriteCaseReports(string outputRoot, RunResult result)
    {
        Directory.CreateDirectory(outputRoot);
        File.WriteAllText(Path.Combine(outputRoot, $"{result.RunId}.json"),
            JsonSerializer.Serialize(result, Json) + Environment.NewLine);

        var csv = new StringBuilder("case_id,model,point_index,x,y\n");
        AppendSeries(csv, result.CaseId, result.Model1, result.Model1Points);
        AppendSeries(csv, result.CaseId, result.Model2, result.Model2Points);
        File.WriteAllText(Path.Combine(outputRoot, $"{result.RunId}-series.csv"), csv.ToString(),
            new UTF8Encoding(true));
    }

    public static void WriteBatchReports(
        string outputRoot,
        IReadOnlyList<RunResult> results,
        DateTimeOffset? generatedAt = null,
        string? suffix = null)
    {
        Directory.CreateDirectory(outputRoot);
        var timestamp = generatedAt ?? DateTimeOffset.Now;
        var reportSuffix = suffix ?? $"{timestamp:yyyyMMdd-HHmmss}-{Guid.NewGuid():N}";
        var reportId = $"simulation-report-{reportSuffix}";
        File.WriteAllText(Path.Combine(outputRoot, $"{reportId}.json"),
            JsonSerializer.Serialize(results, Json) + Environment.NewLine);

        var manifest = BatchManifestBuilder.Build(
            $"simulation-manifest-{reportSuffix}", timestamp, results);
        File.WriteAllText(Path.Combine(outputRoot, $"{manifest.ManifestId}.json"),
            JsonSerializer.Serialize(manifest, Json) + Environment.NewLine);

        var csv = new StringBuilder(
            "case_id,status,qualification_status,qualification_reason,error_code,sample,model1,model2,x_axis,y_axis,model1_points,model2_points,model1_sha256,model2_sha256,exact_hash_enabled,exact_hash_matches,model1_matches_expected,model2_matches_expected,duration_seconds\n");
        foreach (var result in results)
        {
            csv.Append(Csv(result.CaseId)).Append(',').Append(result.Status).Append(',')
                .Append(result.Qualification.Status).Append(',')
                .Append(result.Qualification.Reason).Append(',')
                .Append(result.Error?.Code).Append(',')
                .Append(Csv(result.Sample)).Append(',').Append(Csv(result.Model1)).Append(',')
                .Append(Csv(result.Model2)).Append(',').Append(Csv(result.XAxis)).Append(',')
                .Append(Csv(result.YAxis)).Append(',').Append(result.Model1PointCount).Append(',')
                .Append(result.Model2PointCount).Append(',').Append(result.Model1Sha256).Append(',')
                .Append(result.Model2Sha256).Append(',').Append(result.ExactHashComparison.Enabled).Append(',')
                .Append(result.ExactHashComparison.Matches).Append(',')
                .Append(result.Model1MatchesExpected).Append(',')
                .Append(result.Model2MatchesExpected).Append(',')
                .AppendLine(result.DurationSeconds.ToString("F3", CultureInfo.InvariantCulture));
        }
        File.WriteAllText(Path.Combine(outputRoot, $"{reportId}.csv"), csv.ToString(),
            new UTF8Encoding(true));

        var markdown = new StringBuilder();
        markdown.AppendLine("# Rapport de simulations TracerLPM").AppendLine()
            .AppendLine($"Généré le {timestamp:yyyy-MM-dd HH:mm:ss zzz}.").AppendLine()
            .AppendLine(
                $"Cas : {manifest.Counts.Total}; succès : {manifest.Counts.Success}; " +
                $"échecs techniques : {manifest.Counts.TechnicalFailure}; " +
                $"résultats invalides : {manifest.Counts.InvalidOutput}; " +
                $"qualifiés : {manifest.Counts.Qualified}; non qualifiés : {manifest.Counts.NotQualified}.")
            .AppendLine().AppendLine("| Cas | Issue | Qualification | Motif | Points | Durée |")
            .AppendLine("|---|---|---|---|---:|---:|");
        foreach (var result in results)
        {
            markdown.AppendLine(
                $"| {result.CaseId} | {result.Status} | {result.Qualification.Status} | " +
                $"{result.Qualification.Reason} | {result.Model1PointCount} + " +
                $"{result.Model2PointCount} | {result.DurationSeconds:F1} s |");
        }
        markdown.AppendLine().AppendLine("## Empreintes numériques").AppendLine();
        foreach (var result in results)
        {
            markdown.AppendLine(
                $"- `{result.CaseId}` — {result.Model1}: `{result.Model1Sha256}`; " +
                $"{result.Model2}: `{result.Model2Sha256}`");
        }
        markdown.AppendLine().AppendLine(
            "Une exécution sans références numériques et sans tolérances explicites reste non qualifiée. " +
            "Le contrôle exact par hash, lorsqu'il est configuré, est rapporté séparément.");
        File.WriteAllText(Path.Combine(outputRoot, $"{reportId}.md"), markdown.ToString(),
            new UTF8Encoding(false));
    }

    private static void AppendSeries(
        StringBuilder csv,
        string caseId,
        string model,
        IReadOnlyList<SeriesPoint> points)
    {
        foreach (var point in points)
        {
            csv.Append(Csv(caseId)).Append(',').Append(Csv(model)).Append(',')
                .Append(point.Index).Append(',')
                .Append(point.X.ToString("R", CultureInfo.InvariantCulture)).Append(',')
                .AppendLine(point.Y.ToString("R", CultureInfo.InvariantCulture));
        }
    }

    private static string Csv(string value) =>
        value.IndexOfAny([',', '"', '\r', '\n']) >= 0
            ? $"\"{value.Replace("\"", "\"\"")}\""
            : value;
}
