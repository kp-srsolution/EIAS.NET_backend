using System;
using System.IO;
using Microsoft.Data.Sqlite;

namespace myfirstapi.Services
{
    public class BackupService
    {
        private readonly string _dbPath;
        private readonly string _backupFolder;

        public BackupService(string dbPath, string backupFolder)
        {
            _dbPath = dbPath;
            _backupFolder = backupFolder;
        }

        public string CreateBackup()
        {
            try
            {
                if (!Directory.Exists(_backupFolder))
                    Directory.CreateDirectory(_backupFolder);

                string timestamp = DateTime.Now.ToString("yyyyMMdd_HHmmss");
                string backupFile = Path.Combine(_backupFolder, $"Backup_{timestamp}.db");

                using var source = new SqliteConnection($"Data Source={_dbPath}");
                using var destination = new SqliteConnection($"Data Source={backupFile}");

                source.Open();
                destination.Open();
                source.BackupDatabase(destination);

                return backupFile;
            }
            catch (Exception ex)
            {
                throw new Exception($"Backup failed: {ex.Message}");
            }
        }
    }
}
