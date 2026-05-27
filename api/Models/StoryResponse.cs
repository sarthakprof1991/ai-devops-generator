namespace AiDevOpsGenerator.Api.Models;

/// <summary>
/// Structured story + tasks the AI produces. The production version also returns:
///   - per-task confidence ("high"|"medium"|"low") with a one-sentence reason
///   - a testCases array with structured Action/Expected steps (when enabled)
///   - a server-minted generationId for linking feedback back to this exact output
///   - acceptance criteria in GIVEN/WHEN/THEN format with hard category coverage
/// The demo keeps the shape minimal so the JSON contract is obvious at a glance.
/// </summary>
public class StoryResponse
{
    public Story Story { get; set; } = new();
    public List<TaskItem> Tasks { get; set; } = new();
}

public class Story
{
    public string Title { get; set; } = string.Empty;
    public string Description { get; set; } = string.Empty;
    public List<string> AcceptanceCriteria { get; set; } = new();
}

public class TaskItem
{
    public string Title { get; set; } = string.Empty;
    public string Description { get; set; } = string.Empty;
}
