namespace MixcodderAPI.Models
{
    public class IstatistikOzetDto
    {
        public int ToplamUrun { get; set; }
        public decimal ToplamSatisCirosu { get; set; }
        public decimal ToplamMaliyet { get; set; }
        public int StokHareketleri { get; set; }
    }

    public class ZamanSerisiNoktaDto
    {
        public DateTime Tarih { get; set; }
        public string TarihStr { get; set; } = string.Empty;
        public int SatisAdedi { get; set; }
        public decimal Ciro { get; set; }
    }

    public class KritikStokDto
    {
        public int ParcaId { get; set; }
        public string UrunAdi { get; set; } = string.Empty;
        public int StokAdedi { get; set; }
        public int MinSeviye { get; set; }
    }
}
