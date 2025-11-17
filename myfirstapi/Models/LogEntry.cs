using System;
using System.ComponentModel.DataAnnotations;

namespace myfirstapi.Models
{
    public class LogEntry
    {
        [Key]
        public int Id { get; set; }
        public string? QRCodeData { get; set; }
        public string? ImagePath { get; set; }
        public string? Status { get; set; }
        public string? Module { get; set; }
        public DateTime? Timestamp { get; set; } = DateTime.Now;
    }
}
