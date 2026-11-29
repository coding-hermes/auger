# AUG-210 red proof — the contended-child regression tests fail against the pre-fix parent

- Date: 2026-11-29T22:53:11Z
- Worktree: /home/kara/worktrees/auger-AUG-210 (branch wt/AUG-210)
- Defect: tests/test_auger.py::test_a_broken_verb_fails_exactly_one_named_test asserts the
  literal `1 failed, 3 passed` on a child pytest suite; when ambient contention makes the
  child's live arms unrunnable, the literal can never hold and the parent FAILs on a GREEN
  tree. Measured in `.gitreins/history/2026-11-25/e0f06ebc/verdict.json` at graded commit
  4638a30 (`1 failed, 874 passed, 3 skipped`, first failing id = the broken-verb test); the
  same tree graded tier1 PASS at 2026-11-25T02:50Z (run 0f8a60b3) with no sentinel present.
- TWO measured unobservable-child shapes, both covered by this fix:
  1. the board row's shape: the child's copied-conftest QA-AUGER-14 substrate preflight
     prints `AUGER_BLOCKED_BY: ...` at session start (family-wide holder present) and the
     four arms convert to skips;
  2. the shape measured LIVE during this task, gate pytest arm on this host 2026-11-29
     (~22:45Z): the DuckBrain HTTP server restarted mid-gate, every live fixture read
     `Connection refused`, the child's arms skipped at the `live_service` fixture with NO
     sentinel — child report exactly `ssss / 4 skipped in 0.01s`, parent FAIL with
     `expected exactly one failure, got: ssss ... 4 skipped in 0.01s`. The classification
     covers both: the sentinel names the holder; the sentinel-less arms-skipped summary
     names the ambient substrate state. A child that RAN its four arms and got any other
     shape still fails the unchanged exact assertions.
- Pre-fix revision required by the board row: tests/test_auger.py at **f08f0b2**
  (`merge: AUG-209 — 503 SERIALIZER_LOCKED ...`, an ancestor of base 65ab42d). The
  broken-verb parent block is byte-identical between f08f0b2 and 65ab42d
  (`diff <(git show f08f0b2:tests/test_auger.py) <(git show 65ab42d:tests/test_auger.py)`
  touches only the AUG-211/AUG-212 regions, not the broken-verb test).

## Method

The new AUG-210 regression tests (end-to-end decoy-holder classification, the sentinel-form
and substrate-outage simulations, plus the clean-report negative control) were kept in
tests/test_auger.py while ONLY the fixed parent-test machinery (the
`_child_blocked_by_line` helper, the `_CHILD_ARMS_SKIPPED_RE` skip branch, the sentinel
skip branch, and the AUG-210 docstring paragraph) was replaced by the byte-identical
parent body extracted from `git show f08f0b2:tests/test_auger.py` (splice script:
`~/.hermes/cache/scratch/aug210_splice.py`; asserts the variant has no helper and neither
skip branch, and that every new test survives). The suite was then run against that
variant and the file restored; the restored fixed file was verified byte-identical
(`git diff --stat` insertions-only) and re-passes the green run below.

Command (both runs):

    DUCKBRAIN_URL=http://127.0.0.1:3000 .venv/bin/python -m pytest \
      'tests/test_auger.py::test_a_full_fleet_holder_blocks_the_child_into_a_named_skip' \
      'tests/test_auger.py::test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form' \
      'tests/test_auger.py::test_a_free_child_report_still_grades_the_exact_shape' -v

Interpreter: .venv Python 3.11.15, pytest 9.2.0 (ruff pin 0.15.22 installed for the gate's
lint arm; the lint arm scopes to auger.py, which this change does not touch).

## RED against f08f0b2's parent body (pytest rc=1 — expected)

The end-to-end case is the board row's defect reproduced exactly: the decoy full-fleet
holder (pid 750834) is seen by the REAL child session's copied conftest, the child prints
the sentinel and converts its four live arms to skips (`ssss` = 4 skips), and the OLD
parent's exact-shape assertion fails on a green tree. The `[substrate-skips-without-sentinel]`
case is the 2026-11-29 live-measured shape failing the same old assertion.

- `test_a_full_fleet_holder_blocks_the_child_into_a_named_skip` FAILED
- `test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[409-push-probe]` FAILED
- `test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[foreign-lock-holder]` FAILED
- `test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[substrate-skips-without-sentinel]` FAILED
- `test_a_free_child_report_still_grades_the_exact_shape` PASSED — expected: it is the
  NEGATIVE CONTROL (a clean report must never be classified as blocked); it exercises the
  unchanged exact-shape assertions and passes on both the old and the new parent, so it is
  deliberately not part of the red set.

Full captured output:

```text
============================= test session starts ==============================
platform linux -- Python 3.11.15, pytest-9.2.0, pluggy-1.7.0 -- /home/kara/worktrees/auger-AUG-210/.venv/bin/python
cachedir: .pytest_cache
rootdir: /home/kara/worktrees/auger-AUG-210
configfile: pytest.ini
collecting ... collected 5 items

tests/test_auger.py::test_a_full_fleet_holder_blocks_the_child_into_a_named_skip FAILED [ 20%]
tests/test_auger.py::test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[409-push-probe] FAILED [ 40%]
tests/test_auger.py::test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[foreign-lock-holder] FAILED [ 60%]
tests/test_auger.py::test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[substrate-skips-without-sentinel] FAILED [ 80%]
tests/test_auger.py::test_a_free_child_report_still_grades_the_exact_shape PASSED [100%]

=================================== FAILURES ===================================
_________ test_a_full_fleet_holder_blocks_the_child_into_a_named_skip __________

tmp_path = PosixPath('/mnt/ssd/tmp/pytest-of-kara/pytest-8054/test_a_full_fleet_holder_block0')
capsys = <_pytest.capture.CaptureFixture object at 0x7a211dc93990>

    def test_a_full_fleet_holder_blocks_the_child_into_a_named_skip(tmp_path, capsys):
        """End to end: an injected full-fleet sync holder makes the real child a named skip.
    
        The decoy process's /proc cmdline matches conftest.FULL_FLEET_SYNC_MARKER — the
        SAME injected-process-list seam QA-AUGER-14's substrate_preflight already
        unit-tests — but here the sentinel is seen by the REAL child session (its copied
        conftest), not by a stub. The child must convert its four live arms to skips, and
        the parent must classify that as a named skip carrying the blocked-by line, never
        the exact-shape AssertionError.
        """
        decoy = subprocess.Popen(
            [
                "/bin/bash",
                "-c",
                "exec -a 'node bin/duckbrain.ts s3 sync all push' sleep 120",
            ]
        )
        try:
            # Premise: the preflight's own process scan sees the decoy, so the child's
            # session start cannot miss it.
            holders = conftest._full_fleet_sync_holders()
            assert any(pid == decoy.pid for pid, _ in holders), holders
            with pytest.raises(pytest.skip.Exception) as skipped:
>               test_a_broken_verb_fails_exactly_one_named_test(tmp_path, None)

tests/test_auger.py:6517: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

tmp_path = PosixPath('/mnt/ssd/tmp/pytest-of-kara/pytest-8054/test_a_full_fleet_holder_block0')
live_service = None

    def test_a_broken_verb_fails_exactly_one_named_test(tmp_path, live_service):
        """The acceptance criterion, proved by RUNNING a suite with one verb deliberately broken.
    
        A child suite of four deterministic tests covers four verbs. Only the toggle's write is
        broken. The observed result must be EXACTLY ONE failure, and it must be the test that
        names the toggle: a zero means the suite never observed the broken write, and a cascade is
        the signature of one failing test corrupting the next (shared state, order dependence).
        Both fail this test.
        """
        child = tmp_path / "childtests"
        child.mkdir()
        nonce = uuid.uuid4().hex[:8]
        # The child gets its OWN conftest.py (copied, not imported) and its own rootdir via -c, so
        # it can never pick up this session's already-imported `conftest` module or its fixtures.
        shutil.copy(str(REPO_ROOT / "tests" / "conftest.py"), str(child / "conftest.py"))
        (child / f"test_broken_{nonce}.py").write_text(BROKEN_VERB_SUITE)
        (child / "pytest-child.ini").write_text("[pytest]\n")
    
        env = {
            **os.environ,
            "PYTHONPATH": str(REPO_ROOT),
            # The nested suite runs while THIS session holds the substrate lock (the
            # session-scoped `live_service` this test itself depends on); its copied
            # conftest must inherit that hold instead of flocking against it — a second
            # flock here self-deadlocks (parent waits on this subprocess.run, the child's
            # `live_service` waits on the parent's session end). See
            # conftest.SUBSTRATE_LOCK_INHERITED_ENV.
            conftest.SUBSTRATE_LOCK_INHERITED_ENV: "1",
        }
        # Absolute interpreter: a RELATIVE PATH entry makes sys.executable relative too, and this
        # call runs with cwd set to a scratch child dir, so a relative argv[0] resolves against the
        # wrong directory (FileNotFoundError) before the assertion can execute. Same defect and fix
        # as run_auger in tests/test_spec_repository_root.py.
        interpreter = os.path.abspath(sys.executable)
        proc = subprocess.run(
            [
                interpreter,
                "-m",
                "pytest",
                "-c",
                "pytest-child.ini",
                f"test_broken_{nonce}.py",
                "-p",
                "no:cacheprovider",
                "-q",
                "--no-header",
                "-rf",
            ],
            cwd=str(child),
            capture_output=True,
            text=True,
            env=env,
        )
        report = proc.stdout + proc.stderr
        print("\n" + report)  # auditable under -s, and on failure
    
>       assert "1 failed, 3 passed" in report, (
            f"expected exactly one failure, got:\n{report}"
        )
E       AssertionError: expected exactly one failure, got:
E         AUGER_BLOCKED_BY: full-fleet sync push pid 1011154; live arms will be skipped
E         ssss                                                                     [100%]
E         4 skipped in 0.01s
E         
E       assert '1 failed, 3 passed' in 'AUGER_BLOCKED_BY: full-fleet sync push pid 1011154; live arms will be skipped\nssss                                                                     [100%]\n4 skipped in 0.01s\n'

tests/test_auger.py:6467: AssertionError
----------------------------- Captured stdout call -----------------------------

AUGER_BLOCKED_BY: full-fleet sync push pid 1011154; live arms will be skipped
ssss                                                                     [100%]
4 skipped in 0.01s

_ test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[409-push-probe] _

tmp_path = PosixPath('/mnt/ssd/tmp/pytest-of-kara/pytest-8054/test_a_blocked_child_report_is0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7a211df009d0>
blocked_report = 'AUGER_BLOCKED_BY: full-fleet sync push pid 31337 (probe returned 409 Push in flight); live arms will be skipped\n4 skipped in 0.02s\n'
expect_in_message = '(probe returned 409 Push in flight)'
blocked_by_present = True

    @pytest.mark.parametrize(
        ("blocked_report", "expect_in_message", "blocked_by_present"),
        [
            pytest.param(
                "AUGER_BLOCKED_BY: full-fleet sync push pid 31337 "
                "(probe returned 409 Push in flight); live arms will be skipped\n"
                "4 skipped in 0.02s\n",
                "(probe returned 409 Push in flight)",
                True,
                id="409-push-probe",
            ),
            pytest.param(
                "AUGER_BLOCKED_BY: foreign AUGER_TEST_LOCK holder pid 909; "
                "live arms will be skipped\n4 skipped in 0.02s\n",
                "foreign AUGER_TEST_LOCK holder pid 909",
                True,
                id="foreign-lock-holder",
            ),
            pytest.param(
                # The SECOND measured ambient shape (2026-11-29 gate pytest arm, this
                # host): the substrate died mid-run, so the arms skipped at the
                # live_service fixture — NO sentinel in the child's report at all.
                "ssss                                                                     [100%]\n"
                "4 skipped in 0.01s\n",
                "4 skipped in 0.01s",
                False,
                id="substrate-skips-without-sentinel",
            ),
        ],
    )
    def test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form(
        tmp_path, monkeypatch, blocked_report, expect_in_message, blocked_by_present
    ):
        """Every measured unobservable-child shape classifies as a named skip — hermetic.
    
        subprocess.run is stubbed so the parent's real body runs to its classification
        with a child report carrying each ambient shape: the QA-AUGER-14 sentinel forms
        (blocked-by line present) and the sentinel-less substrate-outage skip. The
        outcome must be a named skip carrying the child's own words, never the
        exact-shape fail.
        """
    
        def fake_run(cmd, **kwargs):
            return subprocess.CompletedProcess(
                cmd, returncode=0, stdout=blocked_report, stderr=""
            )
    
        monkeypatch.setattr(subprocess, "run", fake_run)
        with pytest.raises(pytest.skip.Exception) as skipped:
>           test_a_broken_verb_fails_exactly_one_named_test(tmp_path, None)

tests/test_auger.py:6580: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

tmp_path = PosixPath('/mnt/ssd/tmp/pytest-of-kara/pytest-8054/test_a_blocked_child_report_is0')
live_service = None

    def test_a_broken_verb_fails_exactly_one_named_test(tmp_path, live_service):
        """The acceptance criterion, proved by RUNNING a suite with one verb deliberately broken.
    
        A child suite of four deterministic tests covers four verbs. Only the toggle's write is
        broken. The observed result must be EXACTLY ONE failure, and it must be the test that
        names the toggle: a zero means the suite never observed the broken write, and a cascade is
        the signature of one failing test corrupting the next (shared state, order dependence).
        Both fail this test.
        """
        child = tmp_path / "childtests"
        child.mkdir()
        nonce = uuid.uuid4().hex[:8]
        # The child gets its OWN conftest.py (copied, not imported) and its own rootdir via -c, so
        # it can never pick up this session's already-imported `conftest` module or its fixtures.
        shutil.copy(str(REPO_ROOT / "tests" / "conftest.py"), str(child / "conftest.py"))
        (child / f"test_broken_{nonce}.py").write_text(BROKEN_VERB_SUITE)
        (child / "pytest-child.ini").write_text("[pytest]\n")
    
        env = {
            **os.environ,
            "PYTHONPATH": str(REPO_ROOT),
            # The nested suite runs while THIS session holds the substrate lock (the
            # session-scoped `live_service` this test itself depends on); its copied
            # conftest must inherit that hold instead of flocking against it — a second
            # flock here self-deadlocks (parent waits on this subprocess.run, the child's
            # `live_service` waits on the parent's session end). See
            # conftest.SUBSTRATE_LOCK_INHERITED_ENV.
            conftest.SUBSTRATE_LOCK_INHERITED_ENV: "1",
        }
        # Absolute interpreter: a RELATIVE PATH entry makes sys.executable relative too, and this
        # call runs with cwd set to a scratch child dir, so a relative argv[0] resolves against the
        # wrong directory (FileNotFoundError) before the assertion can execute. Same defect and fix
        # as run_auger in tests/test_spec_repository_root.py.
        interpreter = os.path.abspath(sys.executable)
        proc = subprocess.run(
            [
                interpreter,
                "-m",
                "pytest",
                "-c",
                "pytest-child.ini",
                f"test_broken_{nonce}.py",
                "-p",
                "no:cacheprovider",
                "-q",
                "--no-header",
                "-rf",
            ],
            cwd=str(child),
            capture_output=True,
            text=True,
            env=env,
        )
        report = proc.stdout + proc.stderr
        print("\n" + report)  # auditable under -s, and on failure
    
>       assert "1 failed, 3 passed" in report, (
            f"expected exactly one failure, got:\n{report}"
        )
E       AssertionError: expected exactly one failure, got:
E         AUGER_BLOCKED_BY: full-fleet sync push pid 31337 (probe returned 409 Push in flight); live arms will be skipped
E         4 skipped in 0.02s
E         
E       assert '1 failed, 3 passed' in 'AUGER_BLOCKED_BY: full-fleet sync push pid 31337 (probe returned 409 Push in flight); live arms will be skipped\n4 skipped in 0.02s\n'

tests/test_auger.py:6467: AssertionError
----------------------------- Captured stdout call -----------------------------

AUGER_BLOCKED_BY: full-fleet sync push pid 31337 (probe returned 409 Push in flight); live arms will be skipped
4 skipped in 0.02s

_ test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[foreign-lock-holder] _

tmp_path = PosixPath('/mnt/ssd/tmp/pytest-of-kara/pytest-8054/test_a_blocked_child_report_is1')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7a211e3d4a10>
blocked_report = 'AUGER_BLOCKED_BY: foreign AUGER_TEST_LOCK holder pid 909; live arms will be skipped\n4 skipped in 0.02s\n'
expect_in_message = 'foreign AUGER_TEST_LOCK holder pid 909'
blocked_by_present = True

    @pytest.mark.parametrize(
        ("blocked_report", "expect_in_message", "blocked_by_present"),
        [
            pytest.param(
                "AUGER_BLOCKED_BY: full-fleet sync push pid 31337 "
                "(probe returned 409 Push in flight); live arms will be skipped\n"
                "4 skipped in 0.02s\n",
                "(probe returned 409 Push in flight)",
                True,
                id="409-push-probe",
            ),
            pytest.param(
                "AUGER_BLOCKED_BY: foreign AUGER_TEST_LOCK holder pid 909; "
                "live arms will be skipped\n4 skipped in 0.02s\n",
                "foreign AUGER_TEST_LOCK holder pid 909",
                True,
                id="foreign-lock-holder",
            ),
            pytest.param(
                # The SECOND measured ambient shape (2026-11-29 gate pytest arm, this
                # host): the substrate died mid-run, so the arms skipped at the
                # live_service fixture — NO sentinel in the child's report at all.
                "ssss                                                                     [100%]\n"
                "4 skipped in 0.01s\n",
                "4 skipped in 0.01s",
                False,
                id="substrate-skips-without-sentinel",
            ),
        ],
    )
    def test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form(
        tmp_path, monkeypatch, blocked_report, expect_in_message, blocked_by_present
    ):
        """Every measured unobservable-child shape classifies as a named skip — hermetic.
    
        subprocess.run is stubbed so the parent's real body runs to its classification
        with a child report carrying each ambient shape: the QA-AUGER-14 sentinel forms
        (blocked-by line present) and the sentinel-less substrate-outage skip. The
        outcome must be a named skip carrying the child's own words, never the
        exact-shape fail.
        """
    
        def fake_run(cmd, **kwargs):
            return subprocess.CompletedProcess(
                cmd, returncode=0, stdout=blocked_report, stderr=""
            )
    
        monkeypatch.setattr(subprocess, "run", fake_run)
        with pytest.raises(pytest.skip.Exception) as skipped:
>           test_a_broken_verb_fails_exactly_one_named_test(tmp_path, None)

tests/test_auger.py:6580: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

tmp_path = PosixPath('/mnt/ssd/tmp/pytest-of-kara/pytest-8054/test_a_blocked_child_report_is1')
live_service = None

    def test_a_broken_verb_fails_exactly_one_named_test(tmp_path, live_service):
        """The acceptance criterion, proved by RUNNING a suite with one verb deliberately broken.
    
        A child suite of four deterministic tests covers four verbs. Only the toggle's write is
        broken. The observed result must be EXACTLY ONE failure, and it must be the test that
        names the toggle: a zero means the suite never observed the broken write, and a cascade is
        the signature of one failing test corrupting the next (shared state, order dependence).
        Both fail this test.
        """
        child = tmp_path / "childtests"
        child.mkdir()
        nonce = uuid.uuid4().hex[:8]
        # The child gets its OWN conftest.py (copied, not imported) and its own rootdir via -c, so
        # it can never pick up this session's already-imported `conftest` module or its fixtures.
        shutil.copy(str(REPO_ROOT / "tests" / "conftest.py"), str(child / "conftest.py"))
        (child / f"test_broken_{nonce}.py").write_text(BROKEN_VERB_SUITE)
        (child / "pytest-child.ini").write_text("[pytest]\n")
    
        env = {
            **os.environ,
            "PYTHONPATH": str(REPO_ROOT),
            # The nested suite runs while THIS session holds the substrate lock (the
            # session-scoped `live_service` this test itself depends on); its copied
            # conftest must inherit that hold instead of flocking against it — a second
            # flock here self-deadlocks (parent waits on this subprocess.run, the child's
            # `live_service` waits on the parent's session end). See
            # conftest.SUBSTRATE_LOCK_INHERITED_ENV.
            conftest.SUBSTRATE_LOCK_INHERITED_ENV: "1",
        }
        # Absolute interpreter: a RELATIVE PATH entry makes sys.executable relative too, and this
        # call runs with cwd set to a scratch child dir, so a relative argv[0] resolves against the
        # wrong directory (FileNotFoundError) before the assertion can execute. Same defect and fix
        # as run_auger in tests/test_spec_repository_root.py.
        interpreter = os.path.abspath(sys.executable)
        proc = subprocess.run(
            [
                interpreter,
                "-m",
                "pytest",
                "-c",
                "pytest-child.ini",
                f"test_broken_{nonce}.py",
                "-p",
                "no:cacheprovider",
                "-q",
                "--no-header",
                "-rf",
            ],
            cwd=str(child),
            capture_output=True,
            text=True,
            env=env,
        )
        report = proc.stdout + proc.stderr
        print("\n" + report)  # auditable under -s, and on failure
    
>       assert "1 failed, 3 passed" in report, (
            f"expected exactly one failure, got:\n{report}"
        )
E       AssertionError: expected exactly one failure, got:
E         AUGER_BLOCKED_BY: foreign AUGER_TEST_LOCK holder pid 909; live arms will be skipped
E         4 skipped in 0.02s
E         
E       assert '1 failed, 3 passed' in 'AUGER_BLOCKED_BY: foreign AUGER_TEST_LOCK holder pid 909; live arms will be skipped\n4 skipped in 0.02s\n'

tests/test_auger.py:6467: AssertionError
----------------------------- Captured stdout call -----------------------------

AUGER_BLOCKED_BY: foreign AUGER_TEST_LOCK holder pid 909; live arms will be skipped
4 skipped in 0.02s

_ test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[substrate-skips-without-sentinel] _

tmp_path = PosixPath('/mnt/ssd/tmp/pytest-of-kara/pytest-8054/test_a_blocked_child_report_is2')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7a2121e7c590>
blocked_report = 'ssss                                                                     [100%]\n4 skipped in 0.01s\n'
expect_in_message = '4 skipped in 0.01s', blocked_by_present = False

    @pytest.mark.parametrize(
        ("blocked_report", "expect_in_message", "blocked_by_present"),
        [
            pytest.param(
                "AUGER_BLOCKED_BY: full-fleet sync push pid 31337 "
                "(probe returned 409 Push in flight); live arms will be skipped\n"
                "4 skipped in 0.02s\n",
                "(probe returned 409 Push in flight)",
                True,
                id="409-push-probe",
            ),
            pytest.param(
                "AUGER_BLOCKED_BY: foreign AUGER_TEST_LOCK holder pid 909; "
                "live arms will be skipped\n4 skipped in 0.02s\n",
                "foreign AUGER_TEST_LOCK holder pid 909",
                True,
                id="foreign-lock-holder",
            ),
            pytest.param(
                # The SECOND measured ambient shape (2026-11-29 gate pytest arm, this
                # host): the substrate died mid-run, so the arms skipped at the
                # live_service fixture — NO sentinel in the child's report at all.
                "ssss                                                                     [100%]\n"
                "4 skipped in 0.01s\n",
                "4 skipped in 0.01s",
                False,
                id="substrate-skips-without-sentinel",
            ),
        ],
    )
    def test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form(
        tmp_path, monkeypatch, blocked_report, expect_in_message, blocked_by_present
    ):
        """Every measured unobservable-child shape classifies as a named skip — hermetic.
    
        subprocess.run is stubbed so the parent's real body runs to its classification
        with a child report carrying each ambient shape: the QA-AUGER-14 sentinel forms
        (blocked-by line present) and the sentinel-less substrate-outage skip. The
        outcome must be a named skip carrying the child's own words, never the
        exact-shape fail.
        """
    
        def fake_run(cmd, **kwargs):
            return subprocess.CompletedProcess(
                cmd, returncode=0, stdout=blocked_report, stderr=""
            )
    
        monkeypatch.setattr(subprocess, "run", fake_run)
        with pytest.raises(pytest.skip.Exception) as skipped:
>           test_a_broken_verb_fails_exactly_one_named_test(tmp_path, None)

tests/test_auger.py:6580: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

tmp_path = PosixPath('/mnt/ssd/tmp/pytest-of-kara/pytest-8054/test_a_blocked_child_report_is2')
live_service = None

    def test_a_broken_verb_fails_exactly_one_named_test(tmp_path, live_service):
        """The acceptance criterion, proved by RUNNING a suite with one verb deliberately broken.
    
        A child suite of four deterministic tests covers four verbs. Only the toggle's write is
        broken. The observed result must be EXACTLY ONE failure, and it must be the test that
        names the toggle: a zero means the suite never observed the broken write, and a cascade is
        the signature of one failing test corrupting the next (shared state, order dependence).
        Both fail this test.
        """
        child = tmp_path / "childtests"
        child.mkdir()
        nonce = uuid.uuid4().hex[:8]
        # The child gets its OWN conftest.py (copied, not imported) and its own rootdir via -c, so
        # it can never pick up this session's already-imported `conftest` module or its fixtures.
        shutil.copy(str(REPO_ROOT / "tests" / "conftest.py"), str(child / "conftest.py"))
        (child / f"test_broken_{nonce}.py").write_text(BROKEN_VERB_SUITE)
        (child / "pytest-child.ini").write_text("[pytest]\n")
    
        env = {
            **os.environ,
            "PYTHONPATH": str(REPO_ROOT),
            # The nested suite runs while THIS session holds the substrate lock (the
            # session-scoped `live_service` this test itself depends on); its copied
            # conftest must inherit that hold instead of flocking against it — a second
            # flock here self-deadlocks (parent waits on this subprocess.run, the child's
            # `live_service` waits on the parent's session end). See
            # conftest.SUBSTRATE_LOCK_INHERITED_ENV.
            conftest.SUBSTRATE_LOCK_INHERITED_ENV: "1",
        }
        # Absolute interpreter: a RELATIVE PATH entry makes sys.executable relative too, and this
        # call runs with cwd set to a scratch child dir, so a relative argv[0] resolves against the
        # wrong directory (FileNotFoundError) before the assertion can execute. Same defect and fix
        # as run_auger in tests/test_spec_repository_root.py.
        interpreter = os.path.abspath(sys.executable)
        proc = subprocess.run(
            [
                interpreter,
                "-m",
                "pytest",
                "-c",
                "pytest-child.ini",
                f"test_broken_{nonce}.py",
                "-p",
                "no:cacheprovider",
                "-q",
                "--no-header",
                "-rf",
            ],
            cwd=str(child),
            capture_output=True,
            text=True,
            env=env,
        )
        report = proc.stdout + proc.stderr
        print("\n" + report)  # auditable under -s, and on failure
    
>       assert "1 failed, 3 passed" in report, (
            f"expected exactly one failure, got:\n{report}"
        )
E       AssertionError: expected exactly one failure, got:
E         ssss                                                                     [100%]
E         4 skipped in 0.01s
E         
E       assert '1 failed, 3 passed' in 'ssss                                                                     [100%]\n4 skipped in 0.01s\n'

tests/test_auger.py:6467: AssertionError
----------------------------- Captured stdout call -----------------------------

ssss                                                                     [100%]
4 skipped in 0.01s

=========================== short test summary info ============================
FAILED tests/test_auger.py::test_a_full_fleet_holder_blocks_the_child_into_a_named_skip
FAILED tests/test_auger.py::test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[409-push-probe]
FAILED tests/test_auger.py::test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[foreign-lock-holder]
FAILED tests/test_auger.py::test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[substrate-skips-without-sentinel]
========================= 4 failed, 1 passed in 2.01s ==========================
```

## GREEN on the fixed tree (pytest rc=0)

Same command against the restored fixed file — all five pass, including the negative
control (rc=0):

```text
============================= test session starts ==============================
platform linux -- Python 3.11.15, pytest-9.2.0, pluggy-1.7.0 -- /home/kara/worktrees/auger-AUG-210/.venv/bin/python
cachedir: .pytest_cache
rootdir: /home/kara/worktrees/auger-AUG-210
configfile: pytest.ini
collecting ... collected 5 items

tests/test_auger.py::test_a_full_fleet_holder_blocks_the_child_into_a_named_skip PASSED [ 20%]
tests/test_auger.py::test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[409-push-probe] PASSED [ 40%]
tests/test_auger.py::test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[foreign-lock-holder] PASSED [ 60%]
tests/test_auger.py::test_a_blocked_child_report_is_a_named_skip_for_every_sentinel_form[substrate-skips-without-sentinel] PASSED [ 80%]
tests/test_auger.py::test_a_free_child_report_still_grades_the_exact_shape PASSED [100%]

============================== 5 passed in 1.43s ===============================
```

## Fix summary against the acceptance criteria

- AC1: a blocked child is classified as a NAMED skip carrying the child's own words — the
  `AUGER_BLOCKED_BY:` blocked-by line (detected via tests/conftest.py's
  `AUGER_BLOCKED_BY_PREFIX`, never by string-matching the run summary) or, sentinel-less,
  the arms-skipped summary line. Deterministic under ambient contention.
- AC2: the contended path is proven by regression tests IN tests/test_auger.py (the gate's
  pytest arm names that file explicitly): the end-to-end decoy (the injected-process-list
  seam QA-AUGER-14 uses, driving the REAL child session), the hermetic sentinel-form and
  substrate-outage simulations, all RED-proven against f08f0b2 above.
- AC3: with a free substrate the exact-one-failure assertions run byte-identical to
  before — re-proven live on this host pre-fix (`1 passed in 7.99s`, real child, real
  arms) and pinned by the negative-control regression test.
