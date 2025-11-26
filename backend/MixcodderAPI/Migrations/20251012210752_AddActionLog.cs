using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace MixcodderAPI.Migrations
{
    /// <inheritdoc />
    public partial class AddActionLog : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "KullaniciId",
                table: "ActionLogs");

            migrationBuilder.RenameColumn(
                name: "IslemTuru",
                table: "ActionLogs",
                newName: "KullaniciEmail");

            migrationBuilder.RenameColumn(
                name: "Aciklama",
                table: "ActionLogs",
                newName: "Eylem");

            migrationBuilder.AddColumn<string>(
                name: "Detay",
                table: "ActionLogs",
                type: "TEXT",
                nullable: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "Detay",
                table: "ActionLogs");

            migrationBuilder.RenameColumn(
                name: "KullaniciEmail",
                table: "ActionLogs",
                newName: "IslemTuru");

            migrationBuilder.RenameColumn(
                name: "Eylem",
                table: "ActionLogs",
                newName: "Aciklama");

            migrationBuilder.AddColumn<int>(
                name: "KullaniciId",
                table: "ActionLogs",
                type: "INTEGER",
                nullable: true);
        }
    }
}
