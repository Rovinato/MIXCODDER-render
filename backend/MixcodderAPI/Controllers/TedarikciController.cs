using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using MixcodderAPI.Data;
using MixcodderAPI.Models;

namespace MixcodderAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class TedarikciController : ControllerBase
    {
        private readonly AppDbContext _context;

        public TedarikciController(AppDbContext context)
        {
            _context = context;
        }

        // GET: api/Tedarikci
        [HttpGet]
        public async Task<IActionResult> GetAll()
        {
            var tedarikciler = await _context.Tedarikciler.ToListAsync();
            return Ok(tedarikciler);
        }

        // GET: api/Tedarikci/5
        [HttpGet("{id}")]
        public async Task<IActionResult> GetById(int id)
        {
            var tedarikci = await _context.Tedarikciler.FindAsync(id);
            if (tedarikci == null)
                return NotFound();

            return Ok(tedarikci);
        }

        // POST: api/Tedarikci
        [HttpPost]
        public async Task<IActionResult> Add(Tedarikci tedarikci)
        {
            _context.Tedarikciler.Add(tedarikci);
            await _context.SaveChangesAsync();
            return CreatedAtAction(nameof(GetById), new { id = tedarikci.TedarikciId }, tedarikci);
        }

        // PUT: api/Tedarikci/5
        [HttpPut("{id}")]
        public async Task<IActionResult> Update(int id, Tedarikci tedarikci)
        {
            if (id != tedarikci.TedarikciId)
                return BadRequest();

            _context.Entry(tedarikci).State = EntityState.Modified;
            await _context.SaveChangesAsync();

            return NoContent();
        }

        // DELETE: api/Tedarikci/5
        [HttpDelete("{id}")]
        public async Task<IActionResult> Delete(int id)
        {
            var tedarikci = await _context.Tedarikciler.FindAsync(id);
            if (tedarikci == null)
                return NotFound();

            _context.Tedarikciler.Remove(tedarikci);
            await _context.SaveChangesAsync();
            return NoContent();
        }
    }
}
