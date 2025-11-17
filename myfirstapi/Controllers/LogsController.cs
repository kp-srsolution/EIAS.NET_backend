using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using myfirstapi.Data;
using myfirstapi.Models;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using ClosedXML.Excel;

namespace myfirstapi.Controllers
{
    [ApiController]
    [Route("api/log/[controller]")]
    public class LogsController : ControllerBase
    {
        private readonly AppDbContext _context;
        private readonly string _logsFolder = @"D:\EIAS\logs";

        public LogsController(AppDbContext context)
        {
            _context = context;
            Directory.CreateDirectory(_logsFolder);
        }

        [HttpPost("addexcellog")]
        public IActionResult AddLogExcel([FromBody] DetectionLog log)
        {

            // Generate filename based on current day
            var todayFile = Path.Combine(_logsFolder, $"{DateTime.Now:yyyy-MM-dd}.xlsx");

            // Create file if it doesn't exist
            if (!System.IO.File.Exists(todayFile))
            {
                using (var workbook = new XLWorkbook())
                {
                    var ws = workbook.Worksheets.Add("Logs");
                    ws.Cell(1, 1).Value = "Time";
                    ws.Cell(1, 2).Value = "QRCode";
                    ws.Cell(1, 3).Value = "Model";
                    ws.Cell(1, 4).Value = "Status";
                    workbook.SaveAs(todayFile);
                }
            }

            // 4️⃣ Open file and append new entry
            using (var workbook = new XLWorkbook(todayFile))
            {
                var ws = workbook.Worksheet("Logs");
                var nextRow = ws.LastRowUsed().RowNumber() + 1;
                ws.Cell(nextRow, 1).Value = DateTime.Now.ToString("HH:mm:ss");
                ws.Cell(nextRow, 2).Value = log.QRCodeData;
                ws.Cell(nextRow, 3).Value = log.Model;
                ws.Cell(nextRow, 4).Value = log.Status;
                workbook.Save();
            }

            return Ok(new { message = "Log saved successfully.", file = todayFile });
        }

        // 🟢 Add a single log
        [HttpPost("add")]
        public async Task<IActionResult> AddLog([FromBody] LogEntry log)
        {
            log.Timestamp = DateTime.Now;
            if (log == null)
                return BadRequest("Log entry is null.");

            Console.WriteLine(log.ImagePath);
            _context.Logs.Add(log);
            await _context.SaveChangesAsync();

            var logsFolder = @$"D:/EIAS/logs/{log.Module}/{DateTime.Now:yyyy}/{DateTime.Now:MM}";

            

            // 2️⃣ Generate filename based on current day
            var todayFile = Path.Combine(logsFolder, $"{DateTime.Now:dd-MM-yyyy}.xlsx");

            // 3️⃣ Create file if it doesn't exist
            if (!System.IO.File.Exists(todayFile))
            {
                using (var workbook = new XLWorkbook())
                {
                    var ws = workbook.Worksheets.Add("Logs");
                    ws.Cell(1, 1).Value = "Time";
                    ws.Cell(1, 2).Value = "QRCode";
                    ws.Cell(1, 3).Value = "Model";
                    ws.Cell(1, 4).Value = "Status";
                    workbook.SaveAs(todayFile);
                }
            }

            // 4️⃣ Open file and append new entry
            using (var workbook = new XLWorkbook(todayFile))
            {
                var ws = workbook.Worksheet("Logs");
                var nextRow = ws.LastRowUsed().RowNumber() + 1;
                ws.Cell(nextRow, 1).Value = DateTime.Now.ToString("HH:mm:ss");
                ws.Cell(nextRow, 2).Value = log.QRCodeData;
                ws.Cell(nextRow, 3).Value = log.Module;
                ws.Cell(nextRow, 4).Value = log.Status;
                workbook.Save();
            }

            return Ok(log);
        }

        // 🟢 Add multiple logs at once
        [HttpPost("add-multiple")]
        public async Task<IActionResult> AddMultipleLogs([FromBody] List<LogEntry> logs)
        {
            if (logs == null || !logs.Any())
                return BadRequest("No logs provided.");

            await _context.Logs.AddRangeAsync(logs);
            await _context.SaveChangesAsync();

            return Ok(new { message = $"{logs.Count} logs added successfully." });
        }

        // 🟢 Get all logs
        [HttpGet("all")]
        public async Task<IActionResult> GetLogs()
        {
            var logs = await _context.Logs
                .OrderByDescending(l => l.Timestamp)
                .ToListAsync();

            return Ok(logs);
        }

        // 🟢 Get log by ID
        [HttpGet("{id:int}")]
        public async Task<IActionResult> GetLogById(int id)
        {
            var log = await _context.Logs.FindAsync(id);
            if (log == null)
                return NotFound($"Log with ID {id} not found.");

            return Ok(log);
        }

        [HttpGet("search/{qrCodeData}")]
        public IActionResult GetLogsByQRCode(string qrCodeData)
        {
            if (string.IsNullOrWhiteSpace(qrCodeData))
                return BadRequest("QRCodeData cannot be empty.");

            // Case-insensitive search using EF Core
            var logs = _context.Logs
                .Where(l => l.QRCodeData != null && l.QRCodeData.ToLower().Contains(qrCodeData.ToLower()))
                .OrderByDescending(l => l.Timestamp)
                .ToList();

            if (logs.Count == 0)
                return NotFound($"No logs found for QRCodeData containing '{qrCodeData}'.");

            return Ok(logs);
        }


        // 🟡 Update a log entry
        [HttpPut("update/{id:int}")]
        public async Task<IActionResult> UpdateLog(int id, [FromBody] LogEntry updatedLog)
        {
            if (id != updatedLog.Id)
                return BadRequest("ID mismatch.");

            var existingLog = await _context.Logs.FindAsync(id);
            if (existingLog == null)
                return NotFound($"Log with ID {id} not found.");

            existingLog.QRCodeData = updatedLog.QRCodeData;
            existingLog.ImagePath = updatedLog.ImagePath;
            existingLog.Status = updatedLog.Status;
            existingLog.Timestamp = updatedLog.Timestamp;

            _context.Logs.Update(existingLog);
            await _context.SaveChangesAsync();

            return Ok(existingLog);
        }

        // 🔴 Delete a log entry
        [HttpDelete("delete/{id:int}")]
        public async Task<IActionResult> DeleteLog(int id)
        {
            var log = await _context.Logs.FindAsync(id);
            if (log == null)
                return NotFound($"Log with ID {id} not found.");

            _context.Logs.Remove(log);
            await _context.SaveChangesAsync();

            return Ok(new { message = $"Log with ID {id} deleted successfully." });
        }
    }
}

public class DetectionLog
{
    public int Id { get; set; }
    public string? QRCodeData { get; set; }
    public string? ImagePath { get; set; }
    public string? Status { get; set; }
    public string? Model { get; set; }
    public DateTime Timestamp { get; set; } = DateTime.Now;
}