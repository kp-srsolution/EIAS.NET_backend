using Microsoft.AspNetCore.Mvc;
using MyFirst;

namespace myfirstapi.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class LicenseController : ControllerBase
    {
        private readonly LicenseService _licenseService;

        public LicenseController(LicenseService licenseService)
        {
            _licenseService = licenseService;
        }

        // GET: api/license/status
        [HttpGet("status")]
        public IActionResult GetLicenseStatus()
        {
            if (_licenseService.Validate(out string msg))
            {
                return Ok(new { status = "valid", message = msg });
            }
            else
            {
                return Ok(new { status = "invalid", message = msg });
            }
        }
    }
}
