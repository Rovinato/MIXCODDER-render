using System;
using System.ComponentModel.DataAnnotations;

namespace MixcodderAPI.Models
{
    public class Notification
    {
        [Key]
        public int Id { get; set; }

        [Required]
        public string Baslik { get; set; } = string.Empty;

        [Required]
        public string Icerik { get; set; } = string.Empty; // 🔹 Bildirim içeriği

        public string? KullaniciEmail { get; set; } // 🔹 Bildirimi kimin aldığı

        public int? KullaniciId { get; set; } // 🔹 Opsiyonel (isteğe bağlı, ileride ilişkilendirilebilir)

        public DateTime OlusturmaTarihi { get; set; } = DateTime.UtcNow;

        public bool OkunduMu { get; set; } = false;
    }
}
