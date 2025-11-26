using System;
using System.Collections.Generic;

namespace MixcodderAPI.Models;

public class Parca
{
    public int ParcaId { get; set; }
    public required string Ad { get; set; }
    public required string Kategori { get; set; }
    public required string Marka { get; set; }
    public int StokAdedi { get; set; }
    public decimal Fiyat { get; set; }
    public int? GarantiSuresi { get; set; }
    public required string Durum { get; set; }
    public required string RafKodu { get; set; }
    public DateTime? EklenmeTarihi { get; set; }
    public required string OemKodu { get; set; }
    public string? ModelUyumlulugu { get; set; }
    public required string UretimUlkesi { get; set; }
    public int MinimumStokSeviyesi { get; set; } = 5;
    public decimal AlisFiyati { get; set; } = 0;
    public required string BarkodNo { get; set; }

    public List<Satis> Satislar { get; set; } = new();
    public List<ParcaTedarikci> ParcaTedarikciler { get; set; } = new();
}
