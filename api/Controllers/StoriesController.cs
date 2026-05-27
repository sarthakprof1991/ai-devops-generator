using AiDevOpsGenerator.Api.Models;
using AiDevOpsGenerator.Api.Services;
using Microsoft.AspNetCore.Mvc;

namespace AiDevOpsGenerator.Api.Controllers;

/// <summary>
/// POST /api/stories/generate
/// The single endpoint exposed by this demo. Takes a natural-language requirement, calls the
/// AI, returns a structured story + tasks.
///
/// Production exposes far more — feedback collection, refine-via-natural-language, streaming
/// via SSE, repo indexing, sprint stories, test-case generation per existing story, etc.
/// All stripped here for clarity.
/// </summary>
[ApiController]
[Route("api/stories")]
public class StoriesController : ControllerBase
{
    private readonly StoryGenerator _generator;
    private readonly ILogger<StoriesController> _logger;

    public StoriesController(StoryGenerator generator, ILogger<StoriesController> logger)
    {
        _generator = generator;
        _logger = logger;
    }

    [HttpPost("generate")]
    public async Task<IActionResult> Generate([FromBody] StoryRequest request, CancellationToken ct)
    {
        if (request is null || string.IsNullOrWhiteSpace(request.Requirement))
            return BadRequest("Requirement is required.");

        try
        {
            var raw = await _generator.GenerateAsync(request.Requirement, ct);
            // Return the AI's raw JSON string in a wrapper so the UI can inspect both the parsed
            // result and the original text if it wants to (helpful for showing "raw output" mode).
            return Content(raw, "application/json");
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Story generation failed for requirement: {Requirement}", request.Requirement);
            return StatusCode(500, new { error = ex.Message });
        }
    }
}
