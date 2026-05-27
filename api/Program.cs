using AiDevOpsGenerator.Api.Services;

var builder = WebApplication.CreateBuilder(args);

// Register controllers + the service that wraps the OpenAI API call.
// In the production version, this is where we also wire up:
//   - Microsoft.Identity.Web for Entra ID JWT bearer auth
//   - Blob storage clients for vector indexes + feedback + exemplars
//   - The EmbeddingService + RepoIndexer + SummarizationService + ExemplarStore
//   - The RepoContextRetriever that orchestrates RAG across multiple repos
//   - The background ExemplarHostedService for the 6-hour mining loop
// This demo strips all of that out so the working core (story generation) is easy to read.
builder.Services.AddControllers();
builder.Services.AddSingleton<StoryGenerator>();

// CORS — allow the demo UI to call this API when both are running locally on different ports.
// In production we'd restrict to the deployed Static Web App origin only.
builder.Services.AddCors(o => o.AddPolicy("Demo", p => p
    .AllowAnyOrigin()
    .AllowAnyHeader()
    .AllowAnyMethod()));

var app = builder.Build();
app.UseCors("Demo");
app.MapControllers();

// A trivial health endpoint so you can confirm the API is up without authenticating.
// The production version exposes this same shape so Azure App Service's Always On pinger
// can keep the instance warm.
app.MapGet("/health", () => Results.Ok(new { status = "ok", time = DateTime.UtcNow }));

app.Run();
