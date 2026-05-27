using System.Text;
using System.Text.Json;

namespace AiDevOpsGenerator.Api.Services;

/// <summary>
/// Calls OpenAI's chat-completion API and parses the response into a structured story.
///
/// Production differences (stripped from this demo):
///   - RAG: a RepoContextRetriever loads relevant code chunks from a per-repo vector index
///     and prepends them to the system prompt as a "CODE CONTEXT" block.
///   - Exemplar memory: an ExemplarStore retrieves the top-3 most-similar past good stories
///     for this org and injects them as few-shot examples before the user prompt.
///   - Architecture detection: the indexer tags each repo with its architecture type
///     (asp_net_core, react_spa, python_microservice, etc.) — that drives query expansion
///     and AC category selection.
///   - Streaming: production uses SSE (Server-Sent Events) to stream tokens as they're
///     generated so the UI fills in word-by-word. This demo returns the whole response in
///     one shot for simplicity.
///   - Hallucination guard: a post-processor scans for file paths the AI cited but weren't
///     in the retrieved context, and flags them with a warning before the UI sees them.
///   - Model split: production uses gpt-4o for prose generation and gpt-5.5 for repo
///     summarization (different models for different jobs, configured per-pipeline).
/// </summary>
public class StoryGenerator
{
    private readonly HttpClient _http = new();
    private readonly IConfiguration _config;

    public StoryGenerator(IConfiguration config) => _config = config;

    private string ApiKey =>
        _config["OpenAI:ApiKey"]
        ?? Environment.GetEnvironmentVariable("OPENAI_API_KEY")
        ?? throw new InvalidOperationException(
            "OpenAI API key not configured. Set OpenAI:ApiKey in appsettings.Development.json " +
            "or the OPENAI_API_KEY environment variable.");

    /// <summary>Default model. Configurable via appsettings (OpenAI:Model) — in production we
    /// split this across multiple keys: one for prose generation, one for summarization, etc.</summary>
    private string Model => _config["OpenAI:Model"] ?? "gpt-4o";

    public async Task<string> GenerateAsync(string requirement, CancellationToken ct = default)
    {
        var systemPrompt = BuildSystemPrompt(requirement);

        var body = new
        {
            model = Model,
            temperature = 0.2,                       // tightened for reproducibility
            seed = 42,                               // best-effort determinism
            messages = new[]
            {
                new { role = "system", content = systemPrompt }
            }
        };

        using var req = new HttpRequestMessage(HttpMethod.Post, "https://api.openai.com/v1/chat/completions");
        req.Headers.Add("Authorization", $"Bearer {ApiKey}");
        req.Content = new StringContent(JsonSerializer.Serialize(body), Encoding.UTF8, "application/json");

        using var resp = await _http.SendAsync(req, ct);
        resp.EnsureSuccessStatusCode();

        var json = await resp.Content.ReadAsStringAsync(ct);
        using var doc = JsonDocument.Parse(json);
        var content = doc.RootElement
            .GetProperty("choices")[0]
            .GetProperty("message")
            .GetProperty("content")
            .GetString() ?? "";

        // The model occasionally wraps JSON in markdown fences despite the prompt saying not to.
        // Strip them defensively so the UI gets clean parseable JSON.
        return content.Replace("```json", "").Replace("```", "").Trim();
    }

    /// <summary>
    /// The system prompt. In production this is ~600 lines covering grounding rules, schema
    /// constraints, AC category coverage, anti-hallucination guards, placeholder rules,
    /// confidence scoring rubric, and a final self-check checklist. Trimmed here to the
    /// essential schema + format rules so the demo prompt is readable end-to-end.
    /// </summary>
    private static string BuildSystemPrompt(string requirement) => $@"
You are a senior software architect and Agile expert. Return ONLY a JSON object — no commentary,
no markdown fences, no leading or trailing text.

OUTPUT SCHEMA:
{{
  ""story"": {{
    ""title"": ""string — concise scenario name"",
    ""description"": ""string — As a <user>, I want <goal>, so that <business value>"",
    ""acceptanceCriteria"": [
      ""GIVEN <state>, WHEN <action>, THEN <expected result>""
    ]
  }},
  ""tasks"": [
    {{
      ""title"": ""string — Task N - <imperative description>"",
      ""description"": ""string — Objective / Scope / Deliverables / PR Validation""
    }}
  ]
}}

REQUIREMENTS:
- Generate 4–6 acceptance criteria covering happy path, failure scenarios, edge cases, UI behavior.
- Generate 4–6 tasks. At least one each for: implementation, logging/observability, unit tests, QA.
- Every value must be a plain string — no nested objects or arrays inside ""description"" fields.
- Use \n for line breaks inside string values.

REQUIREMENT FROM THE USER:
{requirement}
";
}
