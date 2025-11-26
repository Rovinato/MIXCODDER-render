using Microsoft.EntityFrameworkCore;
using MixcodderAPI.Models;

namespace MixcodderAPI.Data
{
    public class AppDbContext : DbContext
    {
        public AppDbContext(DbContextOptions<AppDbContext> options) : base(options) { }

        public DbSet<Musteri> Musteriler { get; set; }
        public DbSet<Parca> Parcalar { get; set; }
        public DbSet<Tedarikci> Tedarikciler { get; set; }
        public DbSet<Satis> Satislar { get; set; }
        public DbSet<ParcaTedarikci> ParcaTedarikciler { get; set; }
        public DbSet<Kullanici> Kullanicilar { get; set; }
        public DbSet<Notification> Notifications { get; set; }
        public DbSet<ActionLog> ActionLogs { get; set; }


        protected override void OnModelCreating(ModelBuilder modelBuilder)
        {
            modelBuilder.Entity<ParcaTedarikci>()
                .HasKey(pt => new { pt.ParcaId, pt.TedarikciId });
        }
    }
}
