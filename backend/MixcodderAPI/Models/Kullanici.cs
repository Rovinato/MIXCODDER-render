using System.ComponentModel.DataAnnotations;


namespace MixcodderAPI.Models
{
    public class Kullanici
    {
        [Key]
        public int KullaniciId { get; set; }

        [Required]
        public string? KullaniciAdi { get; set; }

        [Required]
        public string? Email { get; set; }

        [Required]
        public string? SifreHash { get; set; }

        public DateTime KayitTarihi { get; set; } = DateTime.Now;
        public bool AktifMi { get; set; } = true;
    }
}
