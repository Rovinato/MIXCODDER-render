using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using MixcodderAPI.Data;
using MixcodderAPI.Models;

namespace MixcodderAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class ParcaTedarikciController : ControllerBase
    {
        private readonly AppDbContext _context;

        public ParcaTedarikciController(AppDbContext context)
        {
            _context = context;
        }

        // ✅ GET: api/ParcaTedarikci
        [HttpGet]
        public async Task<IActionResult> GetAll()
        {
            var parcaTedarikciler = await _context.ParcaTedarikciler
                .Include(pt => pt.Parca)
                .Include(pt => pt.Tedarikci)
                .Select(pt => new
                {
                    pt.ParcaId,
                    ParcaAd = pt.Parca != null ? pt.Parca.Ad : null,
                    pt.TedarikciId,
                    TedarikciAd = pt.Tedarikci != null ? pt.Tedarikci.Ad : null
                })
                .ToListAsync();

            return Ok(parcaTedarikciler);
        }

        // ✅ GET: api/ParcaTedarikci/{parcaId}/{tedarikciId}
        [HttpGet("{parcaId}/{tedarikciId}")]
        public async Task<IActionResult> GetById(int parcaId, int tedarikciId)
        {
            var parcaTedarikci = await _context.ParcaTedarikciler
                .Include(pt => pt.Parca)
                .Include(pt => pt.Tedarikci)
                .FirstOrDefaultAsync(pt => pt.ParcaId == parcaId && pt.TedarikciId == tedarikciId);

            if (parcaTedarikci == null)
                return NotFound("Bu parça–tedarikçi ilişkisi bulunamadı.");

            return Ok(new
            {
                parcaTedarikci.ParcaId,
                ParcaAd = parcaTedarikci.Parca?.Ad,
                parcaTedarikci.TedarikciId,
                TedarikciAd = parcaTedarikci.Tedarikci?.Ad
            });
        }

        // ✅ POST: api/ParcaTedarikci
        [HttpPost]
        public async Task<IActionResult> Add([FromBody] ParcaTedarikci parcaTedarikci)
        {
            if (parcaTedarikci == null)
                return BadRequest("Geçersiz veri gönderildi.");

            // Aynı kayıt zaten var mı kontrol et
            var existing = await _context.ParcaTedarikciler
                .FirstOrDefaultAsync(pt =>
                    pt.ParcaId == parcaTedarikci.ParcaId &&
                    pt.TedarikciId == parcaTedarikci.TedarikciId);

            if (existing != null)
                return Conflict("Bu parça ve tedarikçi ilişkisi zaten mevcut.");

            _context.ParcaTedarikciler.Add(parcaTedarikci);
            await _context.SaveChangesAsync();

            return CreatedAtAction(nameof(GetById),
                new { parcaId = parcaTedarikci.ParcaId, tedarikciId = parcaTedarikci.TedarikciId },
                parcaTedarikci);
        }

        // ✅ PUT: api/ParcaTedarikci/{parcaId}/{tedarikciId}
        [HttpPut("{parcaId}/{tedarikciId}")]
        public async Task<IActionResult> Update(int parcaId, int tedarikciId, [FromBody] ParcaTedarikci updatedRelation)
        {
            if (updatedRelation == null)
                return BadRequest("Güncelleme verisi geçersiz.");

            var existing = await _context.ParcaTedarikciler
                .FirstOrDefaultAsync(pt => pt.ParcaId == parcaId && pt.TedarikciId == tedarikciId);

            if (existing == null)
                return NotFound("Güncellenecek kayıt bulunamadı.");

            // Eski kaydı silip yeni ilişkiyi ekliyoruz
            _context.ParcaTedarikciler.Remove(existing);

            var newRelationExists = await _context.ParcaTedarikciler
                .AnyAsync(pt => pt.ParcaId == updatedRelation.ParcaId && pt.TedarikciId == updatedRelation.TedarikciId);

            if (newRelationExists)
                return Conflict("Yeni belirtilen ilişki zaten mevcut.");

            _context.ParcaTedarikciler.Add(updatedRelation);
            await _context.SaveChangesAsync();

            return Ok("Parça–Tedarikçi ilişkisi başarıyla güncellendi.");
        }

        // ✅ DELETE: api/ParcaTedarikci/{parcaId}/{tedarikciId}
        [HttpDelete("{parcaId}/{tedarikciId}")]
        public async Task<IActionResult> Delete(int parcaId, int tedarikciId)
        {
            var parcaTedarikci = await _context.ParcaTedarikciler
                .FirstOrDefaultAsync(pt => pt.ParcaId == parcaId && pt.TedarikciId == tedarikciId);

            if (parcaTedarikci == null)
                return NotFound("Silinmek istenen kayıt bulunamadı.");

            _context.ParcaTedarikciler.Remove(parcaTedarikci);
            await _context.SaveChangesAsync();

            return NoContent(); // 204
        }
    }
}
