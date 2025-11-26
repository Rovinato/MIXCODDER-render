using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace MixcodderAPI.Migrations
{
    /// <inheritdoc />
    public partial class AddKullaniciEmailToNotification : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.RenameColumn(
                name: "Mesaj",
                table: "Notifications",
                newName: "OlusturmaTarihi");

            migrationBuilder.AddColumn<string>(
                name: "Icerik",
                table: "Notifications",
                type: "TEXT",
                nullable: true);

            migrationBuilder.AddColumn<string>(
                name: "KullaniciEmail",
                table: "Notifications",
                type: "TEXT",
                nullable: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "Icerik",
                table: "Notifications");

            migrationBuilder.DropColumn(
                name: "KullaniciEmail",
                table: "Notifications");

            migrationBuilder.RenameColumn(
                name: "OlusturmaTarihi",
                table: "Notifications",
                newName: "Mesaj");
        }
    }
}
