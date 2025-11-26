using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using MixcodderAPI.Data;
using MixcodderAPI.Models;

namespace MixcodderAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class ParcaController : ControllerBase
    {
        private readonly AppDbContext _context;

        public ParcaController(AppDbContext context)
        {
            _context = context;
        }

        // GET: api/Parca
        [HttpGet]
        public async Task<IActionResult> GetAll()
        {
            var parcalar = await _context.Parcalar.ToListAsync();
            return Ok(parcalar);
        }

        // GET: api/Parca/5
        [HttpGet("{id}")]
        public async Task<IActionResult> GetById(int id)
        {
            var parca = await _context.Parcalar.FindAsync(id);
            if (parca == null)
                return NotFound();

            return Ok(parca);
        }

        // POST: api/Parca
        [HttpPost]
        public async Task<IActionResult> Add(Parca parca)
        {
            _context.Parcalar.Add(parca);
            await _context.SaveChangesAsync();
            return CreatedAtAction(nameof(GetById), new { id = parca.ParcaId }, parca);
        }

        // PUT: api/Parca/5
        [HttpPut("{id}")]
        public async Task<IActionResult> Update(int id, Parca parca)
        {
            if (id != parca.ParcaId)
                return BadRequest();

            _context.Entry(parca).State = EntityState.Modified;
            await _context.SaveChangesAsync();
            return NoContent();
        }

        // DELETE: api/Parca/5
        [HttpDelete("{id}")]
        public async Task<IActionResult> Delete(int id)
        {
            var parca = await _context.Parcalar.FindAsync(id);
            if (parca == null)
                return NotFound();

            _context.Parcalar.Remove(parca);
            await _context.SaveChangesAsync();
            return NoContent();
        }
    }
}
