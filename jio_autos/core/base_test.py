import pytest

from core.driver_factory import DriverFactory
from utils.device_info import (
    attach_device_info_to_allure,
    collect_and_persist,
)
from utils.logger import get_logger, get_observability

logger = get_logger(__name__)
_obs = get_observability()


class BaseTest:

    @pytest.fixture(autouse=True)
    def setup(self, request):
        class_name = self.__class__.__name__
        nodeid = request.node.nodeid

        _obs.set_current_test(nodeid)
        logger.info(f"[{class_name}] setup: creating driver")

        self.driver = DriverFactory.get_driver()
        self._recovery_manager = None

        try:
            device_info = collect_and_persist(
                self.driver,
                test_name=request.node.name,
            )
            _obs.log_device(device_info, module=__name__)
            attach_device_info_to_allure(
                device_info,
                name=f"device_info_{request.node.name}",
            )
        except Exception as exc:
            logger.warning(f"Device info collection skipped: {exc}")

        yield

        logger.info(f"[{class_name}] teardown: quitting driver")
        self._safe_quit_driver()

    def _safe_quit_driver(self) -> None:
        """Quit the driver without raising — teardown must never fail the run."""

        driver = getattr(self, "driver", None)
        if driver is None:
            return
        try:
            driver.quit()
        except Exception as exc:
            logger.warning(f"Error while quitting driver in teardown: {exc}")
        finally:
            self.driver = None
            self._recovery_manager = None

    # ------------------------------------------------------------------
    # Opt-in recovery hooks (not invoked automatically)
    # ------------------------------------------------------------------

    def get_recovery_manager(self):
        """
        Return a lazily-initialised :class:`utils.recovery_manager.RecoveryManager`.

        Not called during setup/teardown — invoke explicitly from tests when
        recovery is required.
        """
        if getattr(self, "_recovery_manager", None) is None:
            from utils.recovery_manager import RecoveryManager

            self._recovery_manager = RecoveryManager(self.driver, module=__name__)
        return self._recovery_manager

    def recover_to_home(self):
        """
        Opt-in hook that runs the enterprise recovery sequence.

        Returns a :class:`utils.recovery_manager.RecoveryResult`. Not enabled
        automatically — call explicitly when needed.
        """
        return self.get_recovery_manager().recover_to_home()

    def is_home_screen(self) -> bool:
        """Opt-in hook — delegates to :meth:`RecoveryManager.is_home_screen`."""
        return self.get_recovery_manager().is_home_screen()

    def run_recovery_if_needed(self):
        """
        Opt-in hook — runs recovery only when the home screen is not detected.

        Returns immediately with ``HOME_ALREADY_PRESENT`` when already on home.
        """
        from utils.recovery_manager import RecoveryReason, RecoveryResult, RecoveryStatus

        manager = self.get_recovery_manager()
        if manager.is_home_screen():
            _obs.log_pass(
                "Home screen already present — recovery skipped",
                module=__name__,
            )
            return RecoveryResult(
                status=RecoveryStatus.ALREADY_HOME,
                recovered=True,
                message="Already on home screen",
                reason=RecoveryReason.HOME_ALREADY_PRESENT,
                total_duration_seconds=0.0,
            )

        _obs.log_navigation(
            "Home screen not detected — starting recovery",
            module=__name__,
        )
        return manager.recover_to_home()

    def collect_failure_diagnostics(
        self,
        exc: BaseException,
        *,
        test_name: str = "",
        failed_locator: str = "",
    ):
        """
        Opt-in hook — classify a failure and capture diagnostic evidence.

        Returns :class:`utils.failure_analyzer.FailureAnalysis`.
        """
        from utils.failure_analyzer import FailureAnalyzer

        return FailureAnalyzer(self.driver, module=__name__).analyze(
            exc,
            test_name=test_name or getattr(_obs, "current_test", ""),
            failed_locator=failed_locator,
        )

    def collect_test_evidence(
        self,
        label: str,
        *,
        category: str = "final_state",
    ):
        """
        Opt-in hook — capture screenshot and page source evidence bundle.

        Returns a dict with ``screenshot_path`` and ``page_source_path``.
        """
        from utils.evidence_manager import EvidenceManager

        return EvidenceManager(self.driver, module=__name__).capture_diagnostics(
            label,
            category=category,
        )
