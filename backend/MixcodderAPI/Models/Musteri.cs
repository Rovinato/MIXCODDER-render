public class Musteri
{
    public int MusteriId { get; set; }
    public string PublicId { get; set; } = Guid.NewGuid().ToString();
    public string Ad { get; set; } = string.Empty;
    public string Soyad { get; set; } = string.Empty;
    public string Telefon { get; set; } = string.Empty;
    public string Sehir { get; set; } = string.Empty;
    public string Email { get; set; } = string.Empty;
    public DateTime? DogumTarihi { get; set; }
    public DateTime? KayitTarihi { get; set; }
    public string? MusteriTipi { get; set; }
    public string Adres { get; set; } = string.Empty;
    public bool? AktifMi { get; set; }

    // geçici olarak yorum satırı yap:
    // public List<Satis> Satislar { get; set; } = new();
}
