namespace AiDevOpsGenerator.Api.Models;

/// <summary>
/// What the user sends from the UI when they click Generate. In production this also carries
/// the connected repos array (for RAG context), optional screenshot attachments (vision API),
/// and a flag for whether to also generate QA test cases. Stripped here to just the requirement
/// so the demo flow is one input → one output.
/// </summary>
public record StoryRequest(string Requirement);
