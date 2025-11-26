namespace MixcodderAPI.Models
{
    public class ParcaTedarikci
    {
        public int ParcaId { get; set; }
        public int TedarikciId { get; set; }

        // Navigation property'ler
        public Parca? Parca { get; set; }
        public Tedarikci? Tedarikci { get; set; }
    }
}
