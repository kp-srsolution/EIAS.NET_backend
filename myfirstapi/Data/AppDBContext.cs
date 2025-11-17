using Microsoft.EntityFrameworkCore;
using myfirstapi.Models;

namespace myfirstapi.Data
{
    public class AppDbContext : DbContext
    {
        public AppDbContext(DbContextOptions<AppDbContext> options)
            : base(options)
        {
        }

        public DbSet<LogEntry> Logs { get; set; }
    }
}
