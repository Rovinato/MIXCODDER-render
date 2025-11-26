using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using MixcodderAPI.Data;
using System.Globalization;
using MixcodderAPI.Models;

namespace MixcodderAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class IstatistikController : ControllerBase
    {
        private readonly AppDbContext _context;
        public IstatistikController(AppDbContext context)
        {
            _context = context;
        }

        // GET: api/Istatistik/ozet
        [HttpGet("ozet")]
        public async Task<IActionResult> Ozet()
        {
            var toplamUrun = await _context.Parcalar.CountAsync();
            var toplamSatisAdedi = await _context.Satislar.CountAsync();

            // Ciro = sum(satis adet * parca fiyat)
            var toplamCiro = await _context.Satislar
                .Join(_context.Parcalar,
                    s => s.ParcaId,
                    p => p.ParcaId,
                    (s, p) => p.Fiyat * s.Adet)
                .SumAsync();

            // Maliyet = sum(satis adet * parca alisFiyati) (null ise 0)
            var toplamMaliyet = await _context.Satislar
                .Join(_context.Parcalar,
                    s => s.ParcaId,
                    p => p.ParcaId,
                    (s, p) => p.AlisFiyati * s.Adet)
                .SumAsync();

            // Basit stok hareketi sayısı: satış sayısı
            var stokHareketleri = toplamSatisAdedi;

            return Ok(new IstatistikOzetDto
            {
                ToplamUrun = toplamUrun,
                ToplamSatisCirosu = toplamCiro,
                ToplamMaliyet = toplamMaliyet,
                StokHareketleri = stokHareketleri
            });
        }

        // GET: api/Istatistik/satis-zaman-serisi?baslangic=2025-10-01&bitis=2025-11-04&grup=gun|ay
        [HttpGet("satis-zaman-serisi")]
        public async Task<IActionResult> SatisZamanSerisi([FromQuery] DateTime? baslangic, [FromQuery] DateTime? bitis, [FromQuery] string? grup = "gun")
        {
            var startUtc = (baslangic?.ToUniversalTime()) ?? DateTime.UtcNow.AddDays(-30);
            var endUtc = (bitis?.ToUniversalTime()) ?? DateTime.UtcNow;

            var query = _context.Satislar
                .Where(s => s.Tarih >= startUtc && s.Tarih <= endUtc);

            if ((grup ?? "gun").ToLower() == "ay")
            {
                var dataAy = await query
                    .Join(_context.Parcalar, s => s.ParcaId, p => p.ParcaId, (s, p) => new { s, p })
                    .GroupBy(x => new { x.s.Tarih.Year, x.s.Tarih.Month })
                    .Select(g => new
                    {
                        yil = g.Key.Year,
                        ay = g.Key.Month,
                        satisAdedi = g.Sum(x => x.s.Adet),
                        ciro = g.Sum(x => x.p.Fiyat * x.s.Adet),
                        tarih = new DateTime(g.Key.Year, g.Key.Month, 1, 0, 0, 0, DateTimeKind.Utc)
                    })
                    .OrderBy(x => x.yil).ThenBy(x => x.ay)
                    .ToListAsync();

                var tz = TimeZoneInfo.FindSystemTimeZoneById("Turkey Standard Time");
                var culture = new CultureInfo("tr-TR");
                var resultAy = dataAy.Select(x => new ZamanSerisiNoktaDto
                {
                    SatisAdedi = x.satisAdedi,
                    Ciro = x.ciro,
                    Tarih = x.tarih,
                    TarihStr = TimeZoneInfo.ConvertTimeFromUtc(x.tarih, tz).ToString("dd MMM yyyy", culture)
                });

                return Ok(resultAy);
            }
            else
            {
                var dataGun = await query
                    .Join(_context.Parcalar, s => s.ParcaId, p => p.ParcaId, (s, p) => new { s, p })
                    .GroupBy(x => new { x.s.Tarih.Year, x.s.Tarih.Month, x.s.Tarih.Day })
                    .Select(g => new
                    {
                        yil = g.Key.Year,
                        ay = g.Key.Month,
                        gun = g.Key.Day,
                        satisAdedi = g.Sum(x => x.s.Adet),
                        ciro = g.Sum(x => x.p.Fiyat * x.s.Adet),
                        tarih = new DateTime(g.Key.Year, g.Key.Month, g.Key.Day, 0, 0, 0, DateTimeKind.Utc)
                    })
                    .OrderBy(x => x.yil).ThenBy(x => x.ay).ThenBy(x => x.gun)
                    .ToListAsync();

                var tz = TimeZoneInfo.FindSystemTimeZoneById("Turkey Standard Time");
                var culture = new CultureInfo("tr-TR");
                var resultGun = dataGun.Select(x => new ZamanSerisiNoktaDto
                {
                    SatisAdedi = x.satisAdedi,
                    Ciro = x.ciro,
                    Tarih = x.tarih,
                    TarihStr = TimeZoneInfo.ConvertTimeFromUtc(x.tarih, tz).ToString("dd MMM yyyy", culture)
                });

                return Ok(resultGun);
            }
        }

        // GET: api/Istatistik/kritik-stok?limit=10
        [HttpGet("kritik-stok")]
        public async Task<IActionResult> KritikStok([FromQuery] int limit = 10)
        {
            var list = await _context.Parcalar
                .Where(p => p.MinimumStokSeviyesi > 0 && p.StokAdedi <= p.MinimumStokSeviyesi)
                .OrderBy(p => p.StokAdedi)
                .ThenBy(p => p.MinimumStokSeviyesi)
                .Take(limit)
                .Select(p => new KritikStokDto
                {
                    ParcaId = p.ParcaId,
                    UrunAdi = p.Ad,
                    StokAdedi = p.StokAdedi,
                    MinSeviye = p.MinimumStokSeviyesi
                })
                .ToListAsync();

            return Ok(list);
        }
    }
}
