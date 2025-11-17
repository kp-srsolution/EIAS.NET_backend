
using Microsoft.EntityFrameworkCore;
using MyFirst;
using myfirstapi.BackgroundTasks;
using myfirstapi.Data;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseSqlite("Data Source=D:/EIAS/logs.db"));

// Register LicenseService as singleton
builder.Services.AddSingleton<LicenseService>();
builder.Services.AddHostedService<WeeklyBackupTask>();

// 1️⃣ Add CORS service
builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowReactApp",
        policy =>
        {
            policy.WithOrigins("http://localhost:3000") // your React app URL
                  .AllowAnyHeader()
                  .AllowAnyMethod();
        });
});

// Add services for controllers
builder.Services.AddControllers();
builder.Services.AddSingleton<MyFirst.Database>();

// ✅ Register IHttpClientFactory for HttpClient injection
builder.Services.AddHttpClient();

// Enable Swagger (API docs)
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

var app = builder.Build();

// Validate license at startup
var licenseService = app.Services.GetRequiredService<LicenseService>();
if (!licenseService.Validate(out string licenseMessage))
{
    Console.WriteLine(licenseMessage);
    throw new Exception("License validation failed. Application cannot start.");
}

Console.WriteLine(licenseMessage); // for info if trial or full license

if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

// 2️⃣ Use CORS before MapControllers
app.UseCors("AllowReactApp");

// app.UseHttpsRedirection();

app.UseAuthorization();

// Map controllers
app.MapControllers();

app.Run();
