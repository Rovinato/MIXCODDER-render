using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Microsoft.IdentityModel.Tokens;
using MixcodderAPI.Data;
using MixcodderAPI.Models;
using System.IdentityModel.Tokens.Jwt;
using System.Security.Claims;
using System.Security.Cryptography;
using System.Text;

namespace MixcodderAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class AuthController : ControllerBase
    {
        private readonly AppDbContext _context;
        private readonly IConfiguration _config;

        public AuthController(AppDbContext context, IConfiguration config)
        {
            _context = context;
            _config = config;
        }

        // 🔹 GET: api/Auth
        [HttpGet]
        public async Task<IActionResult> GetAll()
        {
            var users = await _context.Kullanicilar.ToListAsync();
            return Ok(users);
        }

        // 🔹 GET: api/Auth/{id}
        [HttpGet("{id}")]
        public async Task<IActionResult> GetById(int id)
        {
            var user = await _context.Kullanicilar.FindAsync(id);
            if (user == null)
                return NotFound("Kullanıcı bulunamadı.");
            return Ok(user);
        }

        // 🔹 POST: api/Auth/register
        [HttpPost("register")]
        public async Task<IActionResult> Register(Kullanici kullanici)
        {
            if (kullanici == null)
                return BadRequest("Geçersiz istek gövdesi.");

            if (string.IsNullOrWhiteSpace(kullanici.Email) || string.IsNullOrWhiteSpace(kullanici.KullaniciAdi))
                return BadRequest("E-posta ve kullanıcı adı zorunludur.");

            if (string.IsNullOrWhiteSpace(kullanici.SifreHash))
                return BadRequest("Şifre zorunludur.");
            // Email veya Kullanıcı Adı zaten var mı kontrol et
            if (await _context.Kullanicilar.AnyAsync(x => x.Email == kullanici.Email))
                return BadRequest("Bu e-posta zaten kayıtlı.");
            if (await _context.Kullanicilar.AnyAsync(x => x.KullaniciAdi == kullanici.KullaniciAdi))
                return BadRequest("Bu kullanıcı adı zaten alınmış.");

            kullanici.SifreHash = HashPassword(kullanici.SifreHash);
            kullanici.KayitTarihi = DateTime.UtcNow;
            kullanici.AktifMi = true;

            _context.Kullanicilar.Add(kullanici);
            await _context.SaveChangesAsync();

            return Ok(new { message = "Kayıt başarılı", kullanici.Email });
        }

        // 🔹 POST: api/Auth/login
        [HttpPost("login")]
        public async Task<IActionResult> Login([FromBody] LoginRequest giris)
        {
            // 🔹 Kullanıcıyı email veya kullanıcı adı ile arayalım
            var user = await _context.Kullanicilar
                .FirstOrDefaultAsync(x =>
                    x.Email == giris.Email ||
                    x.KullaniciAdi == giris.Email);

            if (user == null)
                return NotFound("Kullanıcı bulunamadı.");

            if (!VerifyPassword(giris.Password, user.SifreHash))
                return BadRequest("Şifre hatalı.");

            if (!user.AktifMi)
                return BadRequest("Kullanıcı pasif durumda.");

            var token = GenerateJwtToken(user);
            return Ok(new
            {
                message = "Giriş başarılı",
                token,
                kullaniciId = user.KullaniciId,
                kullaniciAdi = user.KullaniciAdi,
                email = user.Email
            });
        }

        // 🔹 PUT: api/Auth/{id}
        [HttpPut("{id}")]
        public async Task<IActionResult> Update(int id, Kullanici guncel)
        {
            var user = await _context.Kullanicilar.FindAsync(id);
            if (user == null)
                return NotFound("Kullanıcı bulunamadı.");

            user.KullaniciAdi = guncel.KullaniciAdi ?? user.KullaniciAdi;
            user.Email = guncel.Email ?? user.Email;
            if (!string.IsNullOrEmpty(guncel.SifreHash))
                user.SifreHash = HashPassword(guncel.SifreHash);
            user.AktifMi = guncel.AktifMi;

            await _context.SaveChangesAsync();
            return Ok(new { message = "Kullanıcı güncellendi", user });
        }

        // 🔹 DELETE: api/Auth/{id}
        [HttpDelete("{id}")]
        public async Task<IActionResult> Delete(int id)
        {
            var user = await _context.Kullanicilar.FindAsync(id);
            if (user == null)
                return NotFound("Kullanıcı bulunamadı.");

            _context.Kullanicilar.Remove(user);
            await _context.SaveChangesAsync();
            return Ok(new { message = "Kullanıcı silindi", id });
        }

        // 🔹 GET: api/Auth/profile (token ile)
        [HttpGet("profile")]
        [Microsoft.AspNetCore.Authorization.Authorize]
        public async Task<IActionResult> GetProfile()
        {
            var email = User.FindFirstValue(ClaimTypes.Email);
            var user = await _context.Kullanicilar.FirstOrDefaultAsync(x => x.Email == email);
            if (user == null)
                return NotFound("Kullanıcı bulunamadı.");

            return Ok(new
            {
                user.KullaniciId,
                user.KullaniciAdi,
                user.Email,
                user.KayitTarihi,
                user.AktifMi
            });
        }

        // 🔐 Yardımcılar
        private string GenerateJwtToken(Kullanici user)
        {
            var jwt = _config.GetSection("Jwt");
            var keyString = jwt["Key"] ?? throw new InvalidOperationException("Jwt:Key configuration is missing.");
            var key = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(keyString));
            var creds = new SigningCredentials(key, SecurityAlgorithms.HmacSha256);

            var claims = new[]
            {
                new Claim(ClaimTypes.NameIdentifier, user.KullaniciId.ToString()),
                new Claim(ClaimTypes.Name, user.KullaniciAdi ?? ""),
                new Claim(ClaimTypes.Email, user.Email ?? "")
            };

            var token = new JwtSecurityToken(
                issuer: jwt["Issuer"],
                audience: jwt["Audience"],
                claims: claims,
                expires: DateTime.UtcNow.AddHours(2),
                signingCredentials: creds
            );

            return new JwtSecurityTokenHandler().WriteToken(token);
        }

        private string HashPassword(string? password)
        {
            if (string.IsNullOrEmpty(password))
                throw new ArgumentException("Password cannot be null or empty.", nameof(password));
            using var sha = SHA256.Create();
            var bytes = sha.ComputeHash(Encoding.UTF8.GetBytes(password));
            return Convert.ToBase64String(bytes);
        }

        private bool VerifyPassword(string? password, string? hash)
        {
            if (string.IsNullOrEmpty(password) || string.IsNullOrEmpty(hash))
                return false;
            var hashed = HashPassword(password);
            return hashed == hash;
        }
    }

    // 🔹 DTO (Data Transfer Object)
    public class LoginRequest
    {
        public string Email { get; set; } = string.Empty;   // kullanıcı adı da olabilir
        public string Password { get; set; } = string.Empty;
    }
}
