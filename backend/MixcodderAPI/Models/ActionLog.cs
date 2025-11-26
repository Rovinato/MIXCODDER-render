using System;
using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace MixcodderAPI.Models
{
    public class ActionLog
    {
        [Key]
        public int Id { get; set; }

        [Required]
        public string KullaniciEmail { get; set; } = string.Empty;

        [Required]
        public string Eylem { get; set; } = string.Empty; // Örn: "Müşteri eklendi"

        public string? Detay { get; set; } // Ek bilgi (örnek: musteriId: 3)
        public DateTime Tarih { get; set; } = DateTime.UtcNow;
    }
}
