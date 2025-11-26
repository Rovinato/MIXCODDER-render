using Microsoft.EntityFrameworkCore;
using MixcodderAPI.Data;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.IdentityModel.Tokens;
using System.Text;
using System.Text.Json.Serialization;
using NSwag;
using NSwag.Generation.Processors.Security;

var builder = WebApplication.CreateBuilder(args);

// 🔹 Controller + JSON döngü koruması
builder.Services.AddControllers()
    .AddJsonOptions(options =>
    {
        options.JsonSerializerOptions.ReferenceHandler = ReferenceHandler.IgnoreCycles;
        options.JsonSerializerOptions.WriteIndented = true;
        options.JsonSerializerOptions.PropertyNameCaseInsensitive = true; // 💪 büyük/küçük fark etmesin
    });

// 🔹 Swagger / OpenAPI (JWT desteği ile)
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddOpenApiDocument(config =>
{
    config.Title = "Mixcodder API";
    config.Version = "v1";

    // 🔒 JWT Bearer desteği Swagger'a tanıtılıyor
    config.AddSecurity("JWT", new OpenApiSecurityScheme
    {
        Type = OpenApiSecuritySchemeType.ApiKey,
        Name = "Authorization",
        In = OpenApiSecurityApiKeyLocation.Header,
        Description = "JWT Bearer token giriniz. Örnek: Bearer {token}"
    });

    config.OperationProcessors.Add(new AspNetCoreOperationSecurityScopeProcessor("JWT"));
});

// 🔹 Veritabanı (SQLite)
builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseSqlite(builder.Configuration.GetConnectionString("DefaultConnection")));

// 🔹 CORS (Django veya diğer frontendler için)
builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowAll", policy =>
    {
        policy.AllowAnyOrigin()
              .AllowAnyMethod()
              .AllowAnyHeader();
    });
});

// ✅ JWT Bearer Authentication (appsettings.json’dan al)
var jwtSection = builder.Configuration.GetSection("Jwt");
var key = Encoding.ASCII.GetBytes(jwtSection["Key"] ?? throw new InvalidOperationException("Jwt:Key configuration is missing."));

builder.Services.AddAuthentication(options =>
{
    options.DefaultAuthenticateScheme = JwtBearerDefaults.AuthenticationScheme;
    options.DefaultChallengeScheme = JwtBearerDefaults.AuthenticationScheme;
})
.AddJwtBearer(options =>
{
    options.TokenValidationParameters = new TokenValidationParameters
    {
        ValidateIssuer = true,
        ValidateAudience = true,
        ValidateIssuerSigningKey = true,
        ValidIssuer = jwtSection["Issuer"] ?? "MixcodderAPI",
        ValidAudience = jwtSection["Audience"] ?? "MixcodderClient",
        IssuerSigningKey = new SymmetricSecurityKey(key)
    };
});

var app = builder.Build();

// 🔹 Swagger UI aktif
app.UseOpenApi();
app.UseSwaggerUi();

// 🔹 Hata yakalayıcı (development ortamında)
if (app.Environment.IsDevelopment())
{
    app.UseDeveloperExceptionPage();
}

// 🔹 CORS aktif
app.UseCors("AllowAll");

// 🔹 JWT Authentication & Authorization aktif
app.UseAuthentication();
app.UseAuthorization();

// 🔹 Controller yönlendirmesi
app.MapControllers();

// 🔹 Seed Data (yalnızca Development ortamında)
if (app.Environment.IsDevelopment())
{
    using (var scope = app.Services.CreateScope())
    {
        var services = scope.ServiceProvider;
        try
        {
            var context = services.GetRequiredService<AppDbContext>();
            DbInitializer.Seed(context);
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Seed sırasında hata oluştu: {ex.Message}");
        }
    }
}

// 🔹 API başlat
app.Run();
