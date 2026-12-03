-- Creates a SQL Server Agent job that runs the insurance sample project every night at 2:15
-- and fails when a test does not pass. Edit the two paths in @command, then run the script
-- on the server in SSMS or with sqlcmd.
--
-- The step is of the type "Operating system (CmdExec)", not "PowerShell": CAT CLI is a
-- program, and CmdExec runs a program the way a command prompt does. catcli run exits with
-- code 10 when a test did not pass, and CmdExec fails the step on any exit code other than 0.
--
-- The step runs as the SQL Server Agent service account, or as a proxy account if you add
-- @proxy_name to sp_add_jobstep. That account needs the license key (catcli instance
-- --setLicenseKey, run as that account) and read access to the folder of this repository.
-- To remove the job again: EXEC msdb.dbo.sp_delete_job @job_name = N'CAT tests';

USE msdb;
GO

EXEC dbo.sp_add_job
    @job_name = N'CAT tests',
    @description = N'Runs the CAT tests and fails when one does not pass.';

EXEC dbo.sp_add_jobstep
    @job_name = N'CAT tests',
    @step_name = N'Run the tests',
    @subsystem = N'CmdExec',
    @command = N'"C:\Program Files\CAT CLI\catcli.exe" run -p "C:\cat-examples\sample-projects\insurance\tests\insurance.cat.yaml" -l Error',
    @cmdexec_success_code = 0,
    @on_success_action = 1,   -- quit the job reporting success
    @on_fail_action = 2;      -- quit the job reporting failure

EXEC dbo.sp_add_jobschedule
    @job_name = N'CAT tests',
    @name = N'Every night at 2:15',
    @freq_type = 4,           -- daily
    @freq_interval = 1,       -- every day
    @active_start_time = 021500;   -- hhmmss

EXEC dbo.sp_add_jobserver
    @job_name = N'CAT tests',
    @server_name = N'(local)';
GO
