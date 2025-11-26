using System.Collections.Generic;

namespace MixcodderAPI.Models
{
    public class Tedarikci
    {
        public int TedarikciId { get; set; }
        public string Ad { get; set; } = string.Empty;
        public string Ulke { get; set; } = string.Empty;
        public string Telefon { get; set; } = string.Empty;
        public string Email { get; set; } = string.Empty;
        public string Adres { get; set; } = string.Empty;
        public string YetkiliAd { get; set; } = string.Empty;
        public bool? AktifMi { get; set; }

        public List<ParcaTedarikci> ParcaTedarikciler { get; set; } = new();
    }
}
