using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using MixcodderAPI.Data;
using MixcodderAPI.Models;
using System.Globalization;

namespace MixcodderAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    [Authorize] // 🔒 sadece giriş yapmış kullanıcılar logları görebilir
    public class ActionLogController : ControllerBase
    {
        private readonly AppDbContext _context;

        public ActionLogController(AppDbContext context)
        {
            _context = context;
        }

        // 🔹 GET: api/ActionLog
        [HttpGet]
        public async Task<IActionResult> GetAll()
        {
            var logs = await _context.ActionLogs
                .OrderByDescending(x => x.Tarih)
                .ToListAsync();

            var tz = TimeZoneInfo.FindSystemTimeZoneById("Turkey Standard Time");
            var culture = new CultureInfo("tr-TR");

            var result = logs.Select(x => new
            {
                x.Id,
                x.KullaniciEmail,
                x.Eylem,
                x.Detay,
                x.Tarih,
                TarihStr = TimeZoneInfo.ConvertTimeFromUtc(DateTime.SpecifyKind(x.Tarih, DateTimeKind.Utc), tz)
                    .ToString("dd MMM yyyy HH:mm", culture)
            });

            return Ok(result);
        }

        // 🔹 GET: api/ActionLog/{id}
        [HttpGet("{id}")]
        public async Task<IActionResult> GetById(int id)
        {
            var log = await _context.ActionLogs.FindAsync(id);
            if (log == null)
                return NotFound("Log bulunamadı.");

            var tz = TimeZoneInfo.FindSystemTimeZoneById("Turkey Standard Time");
            var culture = new CultureInfo("tr-TR");
            var local = TimeZoneInfo.ConvertTimeFromUtc(DateTime.SpecifyKind(log.Tarih, DateTimeKind.Utc), tz);

            var result = new
            {
                log.Id,
                log.KullaniciEmail,
                log.Eylem,
                log.Detay,
                log.Tarih,
                TarihStr = local.ToString("dd MMM yyyy HH:mm", culture)
            };

            return Ok(result);
        }
    }
}
