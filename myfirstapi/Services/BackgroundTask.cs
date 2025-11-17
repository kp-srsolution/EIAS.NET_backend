using Microsoft.Extensions.Hosting;
using System;
using System.IO;
using System.Threading;
using System.Threading.Tasks;
using myfirstapi.Services;

namespace myfirstapi.BackgroundTasks
{
    public class WeeklyBackupTask : BackgroundService
    {
        protected override async Task ExecuteAsync(CancellationToken stoppingToken)
        {
            string dbPath = Path.Combine(@"D:\EIAS", "logs.db");
            string backupFolder = Path.Combine(@"D:\EIAS", "database_backup");
            var backupService = new BackupService(dbPath, backupFolder);

            while (!stoppingToken.IsCancellationRequested)
            {
                var now = DateTime.Now;
                if (now.DayOfWeek == DayOfWeek.Thursday && now.Hour == 10 && now.Minute == 5)
                {
                    backupService.CreateBackup();
                    await Task.Delay(TimeSpan.FromHours(1), stoppingToken); // wait 1 hour to avoid re-triggering
                }

                await Task.Delay(TimeSpan.FromMinutes(5), stoppingToken); // check every 5 min
            }
        }
    }
}
