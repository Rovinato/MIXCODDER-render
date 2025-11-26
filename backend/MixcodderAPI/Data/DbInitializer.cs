using MixcodderAPI.Models;
using System.Security.Cryptography;
using System.Text;

namespace MixcodderAPI.Data
{
    public static class DbInitializer
    {
        public static void Seed(AppDbContext context)
        {
            // Veritabanını oluştur (varsa dokunma)
            context.Database.EnsureCreated();

            // Eğer zaten kullanıcı varsa tekrar ekleme
            if (context.Kullanicilar.Any())
                return;

            // Şifre hashleme metodu
            string HashPassword(string password)
            {
                using var sha = SHA256.Create();
                var bytes = sha.ComputeHash(Encoding.UTF8.GetBytes(password));
                return Convert.ToBase64String(bytes);
            }

            // Örnek kullanıcı
            var admin = new Kullanici
            {
                KullaniciAdi = "Admin",
                Email = "admin@mixcodder.com",
                SifreHash = HashPassword("12345"),
                KayitTarihi = DateTime.Now,
                AktifMi = true
            };

            context.Kullanicilar.Add(admin);
            context.SaveChanges();
        }
    }
}
