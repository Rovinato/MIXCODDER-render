using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Design;
using MixcodderAPI.Data;

namespace MixcodderAPI
{
    public class AppDbContextFactory : IDesignTimeDbContextFactory<AppDbContext>
    {
        public AppDbContext CreateDbContext(string[] args)
        {
            var optionsBuilder = new DbContextOptionsBuilder<AppDbContext>();

            // 💾 SQLite bağlantısı
            optionsBuilder.UseSqlite("Data Source=MixcodderAPI.db");

            return new AppDbContext(optionsBuilder.Options);
        }
    }
}
