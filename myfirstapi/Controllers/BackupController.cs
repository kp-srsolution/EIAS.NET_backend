using Microsoft.AspNetCore.Mvc;
using myfirstapi.Services;

namespace myfirstapi.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class BackupController : ControllerBase
    {
        private readonly BackupService _backupService;

        public BackupController()
        {
            string dbPath = Path.Combine(@"D:\EIAS", "logs.db");
            string backupFolder = Path.Combine(@"D:\EIAS", "database_backup");

            _backupService = new BackupService(dbPath, backupFolder);
        }

        [HttpPost("create")]
        public IActionResult CreateBackup()
        {
            var backupFile = _backupService.CreateBackup();
            return Ok(new { message = "Backup created successfully!", file = backupFile });
        }
    }
}
