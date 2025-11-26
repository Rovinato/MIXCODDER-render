using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using MixcodderAPI.Data;
using MixcodderAPI.Models;
using System.Security.Claims;
using System.Threading.Tasks;

namespace MixcodderAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    [Authorize] // 🔒 Tüm müşteri işlemleri sadece giriş yapmış kullanıcılar için
    public class MusteriController : ControllerBase
    {
        private readonly AppDbContext _context;

        public MusteriController(AppDbContext context)
        {
            _context = context;
        }

        // 🔹 GET: api/Musteri
        [HttpGet]
        public async Task<IActionResult> GetAll()
        {
            var musteriler = await _context.Musteriler.ToListAsync();
            return Ok(musteriler);
        }

        // 🔹 GET: api/Musteri/{id}
        [HttpGet("{id}")]
        public async Task<IActionResult> GetById(int id)
        {
            var musteri = await _context.Musteriler.FindAsync(id);
            if (musteri == null)
                return NotFound("Müşteri bulunamadı.");
            return Ok(musteri);
        }

        // 🔹 POST: api/Musteri
        [HttpPost]
        public async Task<IActionResult> Add([FromBody] Musteri musteri)
        {
            if (musteri == null)
                return BadRequest("Geçersiz müşteri verisi gönderildi.");

            _context.Musteriler.Add(musteri);
            await _context.SaveChangesAsync();

            // 🧾 LOG KAYDI
            var email = User.FindFirstValue(ClaimTypes.Email);
            _context.ActionLogs.Add(new ActionLog
            {
                KullaniciEmail = email ?? "Bilinmiyor",
                Eylem = "Müşteri eklendi",
                Detay = $"Ad: {musteri.Ad} {musteri.Soyad}, ID: {musteri.MusteriId}"
            });

            // 🔔 BİLDİRİM
            _context.Notifications.Add(new Notification
            {
                Baslik = "Yeni Müşteri Eklendi",
                Icerik = $"{musteri.Ad} {musteri.Soyad} sisteme eklendi.",
                OlusturmaTarihi = DateTime.UtcNow,
                OkunduMu = false
            });

            await _context.SaveChangesAsync();

            return Ok(new
            {
                message = "✅ Müşteri başarıyla eklendi ve log/bildirim oluşturuldu.",
                musteri
            });
        }

        // 🔹 PUT: api/Musteri/{id}
        [HttpPut("{id}")]
        public async Task<IActionResult> Update(int id, [FromBody] Musteri guncel)
        {
            var musteri = await _context.Musteriler.FindAsync(id);
            if (musteri == null)
                return NotFound("Müşteri bulunamadı.");

            musteri.Ad = guncel.Ad ?? musteri.Ad;
            musteri.Soyad = guncel.Soyad ?? musteri.Soyad;
            musteri.Telefon = guncel.Telefon ?? musteri.Telefon;
            musteri.Email = guncel.Email ?? musteri.Email;
            musteri.Adres = guncel.Adres ?? musteri.Adres;
            musteri.AktifMi = guncel.AktifMi ?? musteri.AktifMi;

            await _context.SaveChangesAsync();

            // 🧾 LOG
            var email = User.FindFirstValue(ClaimTypes.Email);
            _context.ActionLogs.Add(new ActionLog
            {
                KullaniciEmail = email ?? "Bilinmiyor",
                Eylem = "Müşteri güncellendi",
                Detay = $"Müşteri ID: {musteri.MusteriId}"
            });

            // 🔔 BİLDİRİM
            _context.Notifications.Add(new Notification
            {
                Baslik = "Müşteri Güncellendi",
                Icerik = $"{musteri.Ad} {musteri.Soyad} bilgileri güncellendi.",
                OlusturmaTarihi = DateTime.UtcNow,
                OkunduMu = false
            });

            await _context.SaveChangesAsync();

            return Ok(new
            {
                message = "📝 Müşteri başarıyla güncellendi (log ve bildirim oluşturuldu).",
                musteri
            });
        }

        // 🔹 DELETE: api/Musteri/{id}
        [HttpDelete("{id}")]
        public async Task<IActionResult> Delete(int id)
        {
            var musteri = await _context.Musteriler.FindAsync(id);
            if (musteri == null)
                return NotFound("Müşteri bulunamadı.");

            _context.Musteriler.Remove(musteri);
            await _context.SaveChangesAsync();

            // 🧾 LOG
            var email = User.FindFirstValue(ClaimTypes.Email);
            _context.ActionLogs.Add(new ActionLog
            {
                KullaniciEmail = email ?? "Bilinmiyor",
                Eylem = "Müşteri silindi",
                Detay = $"Silinen Müşteri: {musteri.Ad} {musteri.Soyad} (ID: {id})"
            });

            // 🔔 BİLDİRİM
            _context.Notifications.Add(new Notification
            {
                Baslik = "Müşteri Silindi",
                Icerik = $"{musteri.Ad} {musteri.Soyad} sistemden kaldırıldı.",
                OlusturmaTarihi = DateTime.UtcNow,
                OkunduMu = false
            });

            await _context.SaveChangesAsync();

            return Ok(new
            {
                message = "❌ Müşteri silindi (log ve bildirim oluşturuldu).",
                id
            });
        }
    }
}
