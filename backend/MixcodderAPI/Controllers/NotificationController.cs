using Microsoft.AspNetCore.Mvc;
using MixcodderAPI.Data;
using MixcodderAPI.Models;
using Microsoft.EntityFrameworkCore;
using System.Linq;
using System.Threading.Tasks;
using System.Globalization;
using System.Security.Claims;

namespace MixcodderAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class NotificationController : ControllerBase
    {
        private readonly AppDbContext _context;
        public NotificationController(AppDbContext context)
        {
            _context = context;
        }

        // 🔹 GET: api/Notification
        [HttpGet]
        public async Task<IActionResult> GetAll()
        {
            var list = await _context.Notifications
                .OrderByDescending(x => x.OlusturmaTarihi)
                .ToListAsync();

            var tz = TimeZoneInfo.FindSystemTimeZoneById("Turkey Standard Time");
            var culture = new CultureInfo("tr-TR");

            var result = list.Select(x => new
            {
                x.Id,
                x.Baslik,
                x.Icerik,
                x.KullaniciEmail,
                x.KullaniciId,
                x.OlusturmaTarihi,
                OlusturmaTarihiStr = TimeZoneInfo.ConvertTimeFromUtc(DateTime.SpecifyKind(x.OlusturmaTarihi, DateTimeKind.Utc), tz)
                    .ToString("dd MMM yyyy HH:mm", culture),
                x.OkunduMu
            });

            return Ok(result);
        }

        // 🔹 GET: api/Notification/user/{email}
        [HttpGet("user/{email}")]
        public async Task<IActionResult> GetByUser(string email)
        {
            var list = await _context.Notifications
                .Where(x => x.KullaniciEmail == email)
                .OrderByDescending(x => x.OlusturmaTarihi)
                .ToListAsync();

            if (list == null || !list.Any())
                return NotFound("Bu kullanıcıya ait bildirim bulunamadı.");

            var tz = TimeZoneInfo.FindSystemTimeZoneById("Turkey Standard Time");
            var culture = new CultureInfo("tr-TR");

            var result = list.Select(x => new
            {
                x.Id,
                x.Baslik,
                x.Icerik,
                x.KullaniciEmail,
                x.KullaniciId,
                x.OlusturmaTarihi,
                OlusturmaTarihiStr = TimeZoneInfo.ConvertTimeFromUtc(DateTime.SpecifyKind(x.OlusturmaTarihi, DateTimeKind.Utc), tz)
                    .ToString("dd MMM yyyy HH:mm", culture),
                x.OkunduMu
            });

            return Ok(result);
        }

        // 🔹 POST: api/Notification
        [HttpPost]
        public async Task<IActionResult> AddNotification([FromBody] Notification n)
        {
            if (n == null)
                return BadRequest("Geçersiz bildirim verisi.");

            n.OlusturmaTarihi = DateTime.UtcNow;
            _context.Notifications.Add(n);
            await _context.SaveChangesAsync();

            return Ok(new
            {
                message = "🔔 Bildirim başarıyla eklendi.",
                n
            });
        }

        // 🔹 PUT: api/Notification/read-bulk
        [HttpPut("read-bulk")]
        public async Task<IActionResult> MarkBulkAsRead([FromBody] int[] ids)
        {
            if (ids == null || ids.Length == 0)
                return BadRequest("Geçersiz bildirim listesi.");

            var list = await _context.Notifications
                .Where(n => ids.Contains(n.Id))
                .ToListAsync();

            if (!list.Any())
                return NotFound("Bildirim bulunamadı.");

            foreach (var n in list)
                n.OkunduMu = true;

            await _context.SaveChangesAsync();
            return Ok(new { message = "✅ Bildirimler okundu olarak işaretlendi.", count = list.Count });
        }

        // 🔹 PUT: api/Notification/read-all (token'daki email'e göre veya tümü)
        [HttpPut("read-all")]
        public async Task<IActionResult> MarkAllAsRead([FromQuery] string? email = null)
        {
            var userEmail = email ?? User.FindFirstValue(ClaimTypes.Email);

            var query = _context.Notifications.AsQueryable();
            if (!string.IsNullOrWhiteSpace(userEmail))
                query = query.Where(n => n.KullaniciEmail == userEmail);

            var list = await query.Where(n => !n.OkunduMu).ToListAsync();
            if (!list.Any())
                return Ok(new { message = "ℹ️ Okunmamış bildirim bulunmuyor.", count = 0 });

            foreach (var n in list)
                n.OkunduMu = true;

            await _context.SaveChangesAsync();
            return Ok(new { message = "✅ Tüm bildirimler okundu olarak işaretlendi.", count = list.Count });
        }

        // 🔹 PUT: api/Notification/{id}/read
        [HttpPut("{id}/read")]
        public async Task<IActionResult> MarkAsRead(int id)
        {
            var notif = await _context.Notifications.FindAsync(id);
            if (notif == null)
                return NotFound("Bildirim bulunamadı.");

            notif.OkunduMu = true;
            await _context.SaveChangesAsync();

            return Ok(new
            {
                message = "✅ Bildirim okundu olarak işaretlendi.",
                notif
            });
        }

        // 🔹 DELETE: api/Notification/{id}
        [HttpDelete("{id}")]
        public async Task<IActionResult> Delete(int id)
        {
            var notif = await _context.Notifications.FindAsync(id);
            if (notif == null)
                return NotFound("Bildirim bulunamadı.");

            _context.Notifications.Remove(notif);
            await _context.SaveChangesAsync();

            return Ok(new
            {
                message = "❌ Bildirim silindi.",
                id
            });
        }
    }
}
