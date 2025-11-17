namespace MyFirst
{
    public class LicenseService
    {
        private const int TRIAL_DAYS = 60;
        private readonly string setupDirectory = Path.Combine(AppContext.BaseDirectory, "AppSettings");
        private readonly string trialFileName = "EIAS.lis";
        private readonly string lastRunFileName = "OldRun.txt";

        public LicenseService()
        {
            // Ensure AppSettings directory exists
            if (!Directory.Exists(setupDirectory))
            {
                Directory.CreateDirectory(setupDirectory);
            }
        }

        public bool Validate(out string message)
        {
            message = string.Empty;

            // Check paid license
            var licenseCheck = new License.LicenseManager(); // from license.dll
            if (licenseCheck.IsLicenseValid())
            {
                message = "Full license valid.";
                return true;
            }

            try
            {
                string trialPath = Path.Combine(setupDirectory, trialFileName);
                string lastRunPath = Path.Combine(setupDirectory, lastRunFileName);

                // Clock tampering detection
                if (File.Exists(lastRunPath))
                {
                    string lastRunContents = File.ReadAllText(lastRunPath).Trim();
                    if (DateTime.TryParse(lastRunContents, null, System.Globalization.DateTimeStyles.RoundtripKind, out DateTime lastRunUtc))
                    {
                        if (DateTime.UtcNow < lastRunUtc)
                        {
                            message = "System clock tampering detected.";
                            return false;
                        }
                    }
                }

                // Create trial file if not exists
                if (!File.Exists(trialPath))
                {
                    CreateTrialFile(trialPath);
                    File.WriteAllText(lastRunPath, DateTime.UtcNow.ToString("o"));
                    message = $"You have {TRIAL_DAYS} days remaining in Trail.";
                    return true;
                }

                // Read trial start date
                if (!TryGetTrialStartDate(trialPath, out DateTime trialStartUtc))
                {
                    message = "Trial file corrupted.";
                    return false;
                }

                double daysUsed = (DateTime.UtcNow - trialStartUtc).TotalDays;
                if (daysUsed >= TRIAL_DAYS)
                {
                    message = "Trial expired. Please purchase a license.";
                    return false;
                }

                File.WriteAllText(lastRunPath, DateTime.UtcNow.ToString("o"));
                int daysLeft = TRIAL_DAYS - (int)Math.Floor(daysUsed);
                message = $"{daysLeft} day(s) remaining in Trial.";
                return true;
            }
            catch (Exception ex)
            {
                message = "License validation failed: " + ex.Message;
                return false;
            }
        }

        private void CreateTrialFile(string trialPath)
        {
            File.WriteAllText(trialPath, DateTime.UtcNow.ToString("o"));
        }

        private bool TryGetTrialStartDate(string trialPath, out DateTime startUtc)
        {
            startUtc = DateTime.MinValue;
            try
            {
                string contents = File.ReadAllText(trialPath).Trim();
                return DateTime.TryParse(contents, null, System.Globalization.DateTimeStyles.RoundtripKind, out startUtc);
            }
            catch
            {
                return false;
            }
        }
    }
}
