-- Creates a SQL Server Agent job with two steps: the tests tagged smoke, then the rest, which
-- runs only when every smoke test passed. -i runs only the tests with the tag, -e all the
-- others. Edit the paths in @command and @output_file_name, then run the script on the server.
--
-- A step that fails ends the job (@on_fail_action = 2), so the second step does not run
-- after a failed smoke test. The step type, the account, the license key and the output
-- file are as in create-job.sql; the second step appends to the file (@flags = 2).
-- To remove the job again: EXEC msdb.dbo.sp_delete_job @job_name = N'CAT tests, smoke first';

USE msdb;
GO

EXEC dbo.sp_add_job
    @job_name = N'CAT tests, smoke first',
    @description = N'Runs the CAT smoke tests, and the rest of the tests when they passed.';

EXEC dbo.sp_add_jobstep
    @job_name = N'CAT tests, smoke first',
    @step_id = 1,
    @step_name = N'Smoke tests',
    @subsystem = N'CmdExec',
    @command = N'"C:\Program Files\CAT CLI\catcli.exe" run -p "C:\cat-examples\integrations\sql-server-agent\pipeline-tests.cat.yaml" -i smoke -l Error',
    @cmdexec_success_code = 0,
    @output_file_name = N'C:\cat-examples\cat-tests-smoke-first.log',   -- overwritten by every run
    @on_success_action = 3,   -- go to the next step
    @on_fail_action = 2;      -- quit the job reporting failure

EXEC dbo.sp_add_jobstep
    @job_name = N'CAT tests, smoke first',
    @step_id = 2,
    @step_name = N'The rest of the tests',
    @subsystem = N'CmdExec',
    @command = N'"C:\Program Files\CAT CLI\catcli.exe" run -p "C:\cat-examples\integrations\sql-server-agent\pipeline-tests.cat.yaml" -e smoke -l Error',
    @cmdexec_success_code = 0,
    @output_file_name = N'C:\cat-examples\cat-tests-smoke-first.log',
    @flags = 2,               -- append to the output of the first step
    @on_success_action = 1,   -- quit the job reporting success
    @on_fail_action = 2;      -- quit the job reporting failure

EXEC dbo.sp_add_jobschedule
    @job_name = N'CAT tests, smoke first',
    @name = N'Every night at 2:15',
    @freq_type = 4,
    @freq_interval = 1,
    @active_start_time = 021500;

EXEC dbo.sp_add_jobserver
    @job_name = N'CAT tests, smoke first',
    @server_name = N'(local)';
GO
