using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using MixcodderAPI.Data;
using MixcodderAPI.Models;
using System.Globalization;

namespace MixcodderAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class SatisController : ControllerBase
    {
        private readonly AppDbContext _context;

        public SatisController(AppDbContext context)
        {
            _context = context;
        }

        // GET: api/Satis
        [HttpGet]
        public async Task<IActionResult> GetAll()
        {
            var satislar = await _context.Satislar
                .Include(s => s.Musteri)
                .Include(s => s.Parca)
                .OrderByDescending(s => s.Tarih)
                .ToListAsync();

            var tz = TimeZoneInfo.FindSystemTimeZoneById("Turkey Standard Time");
            var culture = new CultureInfo("tr-TR");

            var result = satislar.Select(s => new
            {
                s.SatisId,
                s.MusteriId,
                s.Musteri,
                s.ParcaId,
                s.Parca,
                s.Adet,
                s.Tarih,
                TarihStr = TimeZoneInfo.ConvertTimeFromUtc(DateTime.SpecifyKind(s.Tarih, DateTimeKind.Utc), tz)
                    .ToString("dd MMM yyyy HH:mm", culture),
                s.OdemeTipi,
                s.FaturaNo,
                s.IskontoOrani,
                s.KargoTakipNo
            });

            return Ok(result);
        }

        // GET: api/Satis/5
        [HttpGet("{id}")]
        public async Task<IActionResult> GetById(int id)
        {
            var satis = await _context.Satislar
                .Include(s => s.Musteri)
                .Include(s => s.Parca)
                .FirstOrDefaultAsync(s => s.SatisId == id);

            if (satis == null)
                return NotFound();

            var tz = TimeZoneInfo.FindSystemTimeZoneById("Turkey Standard Time");
            var culture = new CultureInfo("tr-TR");
            var local = TimeZoneInfo.ConvertTimeFromUtc(DateTime.SpecifyKind(satis.Tarih, DateTimeKind.Utc), tz);

            var result = new
            {
                satis.SatisId,
                satis.MusteriId,
                satis.Musteri,
                satis.ParcaId,
                satis.Parca,
                satis.Adet,
                satis.Tarih,
                TarihStr = local.ToString("dd MMM yyyy HH:mm", culture),
                satis.OdemeTipi,
                satis.FaturaNo,
                satis.IskontoOrani,
                satis.KargoTakipNo
            };

            return Ok(result);
        }

        // POST: api/Satis
        [HttpPost]
        public async Task<IActionResult> Add(Satis satis)
        {
            if (satis.Tarih == default)
                satis.Tarih = DateTime.UtcNow;

            _context.Satislar.Add(satis);
            await _context.SaveChangesAsync();
            return CreatedAtAction(nameof(GetById), new { id = satis.SatisId }, satis);
        }

        // PUT: api/Satis/5
        [HttpPut("{id}")]
        public async Task<IActionResult> Update(int id, Satis satis)
        {
            if (id != satis.SatisId)
                return BadRequest();

            _context.Entry(satis).State = EntityState.Modified;
            await _context.SaveChangesAsync();
            return NoContent();
        }

        // DELETE: api/Satis/5
        [HttpDelete("{id}")]
        public async Task<IActionResult> Delete(int id)
        {
            var satis = await _context.Satislar.FindAsync(id);
            if (satis == null)
                return NotFound();

            _context.Satislar.Remove(satis);
            await _context.SaveChangesAsync();
            return NoContent();
        }
    }
}
