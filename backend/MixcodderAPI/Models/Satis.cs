using System;

namespace MixcodderAPI.Models;

public class Satis
{
    public int SatisId { get; set; }
    public int MusteriId { get; set; }
    public Musteri? Musteri { get; set; }
    public int ParcaId { get; set; }
    public Parca? Parca { get; set; }

    public int Adet { get; set; }
    public DateTime Tarih { get; set; } = DateTime.UtcNow;
    public string? OdemeTipi { get; set; }
    public string? FaturaNo { get; set; }
    public decimal? IskontoOrani { get; set; }
    public string? KargoTakipNo { get; set; }
}
