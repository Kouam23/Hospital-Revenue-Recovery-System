"""
Reports and Analytics Models for Hospital Revenue Recovery System
"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from simple_history.models import HistoricalRecords
from apps.users.models import User


class ReportTemplate(models.Model):
    """
    Report templates for different types of reports
    """
    class ReportType(models.TextChoices):
        MONTHLY_RECOVERY = 'MONTHLY_RECOVERY', _('Monthly Recovery Report')
        INSURANCE_COVERAGE = 'INSURANCE_COVERAGE', _('Insurance Coverage Analysis')
        PAYMENT_PLAN = 'PAYMENT_PLAN', _('Payment Plan Effectiveness')
        FOLLOW_UP = 'FOLLOW_UP', _('Follow-up Success Rates')
        DEBT_AGING = 'DEBT_AGING', _('Outstanding Debt Aging')
        STAFF_PERFORMANCE = 'STAFF_PERFORMANCE', _('Staff Performance Report')
        FINANCIAL_IMPACT = 'FINANCIAL_IMPACT', _('Financial Impact Analysis')
        CUSTOM = 'CUSTOM', _('Custom Report')

    class ReportFormat(models.TextChoices):
        PDF = 'PDF', _('PDF')
        EXCEL = 'EXCEL', _('Excel')
        CSV = 'CSV', _('CSV')
        JSON = 'JSON', _('JSON')

    name = models.CharField(_('template name'), max_length=200)
    report_type = models.CharField(_('report type'), max_length=30, choices=ReportType.choices)
    report_format = models.CharField(_('report format'), max_length=20, choices=ReportFormat.choices)
    description = models.TextField(_('description'), blank=True)
    query_parameters = models.JSONField(_('query parameters'), default=dict)
    is_active = models.BooleanField(_('active'), default=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_report_templates'
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('report template')
        verbose_name_plural = _('report templates')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_report_type_display()})"


class GeneratedReport(models.Model):
    """
    Generated reports with their data and metadata
    """
    class ReportStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        GENERATING = 'GENERATING', _('Generating')
        COMPLETED = 'COMPLETED', _('Completed')
        FAILED = 'FAILED', _('Failed')

    template = models.ForeignKey(
        ReportTemplate,
        on_delete=models.CASCADE,
        related_name='generated_reports'
    )
    report_number = models.CharField(_('report number'), max_length=100, unique=True)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=ReportStatus.choices,
        default=ReportStatus.PENDING
    )
    
    # Report parameters
    start_date = models.DateField(_('start date'), blank=True, null=True)
    end_date = models.DateField(_('end date'), blank=True, null=True)
    parameters = models.JSONField(_('parameters'), default=dict)
    
    # Report data and file
    report_data = models.JSONField(_('report data'), default=dict)
    file_path = models.CharField(_('file path'), max_length=500, blank=True)
    file_size = models.PositiveIntegerField(_('file size'), blank=True, null=True)
    
    # Generation tracking
    generation_started = models.DateTimeField(_('generation started'), blank=True, null=True)
    generation_completed = models.DateTimeField(_('generation completed'), blank=True, null=True)
    error_message = models.TextField(_('error message'), blank=True)
    
    # User tracking
    requested_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='requested_reports'
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('generated report')
        verbose_name_plural = _('generated reports')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.report_number} - {self.template.name}"

    @property
    def generation_time(self):
        if self.generation_started and self.generation_completed:
            return self.generation_completed - self.generation_started
        return None

    @property
    def is_completed(self):
        return self.status == self.ReportStatus.COMPLETED

    @property
    def is_failed(self):
        return self.status == self.ReportStatus.FAILED


class AnalyticsMetric(models.Model):
    """
    Analytics metrics for tracking performance
    """
    class MetricType(models.TextChoices):
        RECOVERY_RATE = 'RECOVERY_RATE', _('Recovery Rate')
        PAYMENT_COLLECTION = 'PAYMENT_COLLECTION', _('Payment Collection')
        FOLLOW_UP_SUCCESS = 'FOLLOW_UP_SUCCESS', _('Follow-up Success')
        DEBT_AGING = 'DEBT_AGING', _('Debt Aging')
        STAFF_PERFORMANCE = 'STAFF_PERFORMANCE', _('Staff Performance')
        INSURANCE_COVERAGE = 'INSURANCE_COVERAGE', _('Insurance Coverage')

    class MetricPeriod(models.TextChoices):
        DAILY = 'DAILY', _('Daily')
        WEEKLY = 'WEEKLY', _('Weekly')
        MONTHLY = 'MONTHLY', _('Monthly')
        QUARTERLY = 'QUARTERLY', _('Quarterly')
        YEARLY = 'YEARLY', _('Yearly')

    metric_type = models.CharField(_('metric type'), max_length=30, choices=MetricType.choices)
    metric_period = models.CharField(_('metric period'), max_length=20, choices=MetricPeriod.choices)
    period_start = models.DateField(_('period start'))
    period_end = models.DateField(_('period end'))
    
    # Metric values
    value = models.DecimalField(_('value'), max_digits=15, decimal_places=4)
    target_value = models.DecimalField(_('target value'), max_digits=15, decimal_places=4, blank=True, null=True)
    previous_value = models.DecimalField(_('previous value'), max_digits=15, decimal_places=4, blank=True, null=True)
    
    # Additional data
    metadata = models.JSONField(_('metadata'), default=dict)
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('analytics metric')
        verbose_name_plural = _('analytics metrics')
        ordering = ['-period_start']
        unique_together = ['metric_type', 'metric_period', 'period_start', 'period_end']

    def __str__(self):
        return f"{self.get_metric_type_display()} - {self.period_start} to {self.period_end}"

    @property
    def percentage_change(self):
        if self.previous_value and self.previous_value != 0:
            return ((self.value - self.previous_value) / self.previous_value) * 100
        return 0

    @property
    def target_achievement(self):
        if self.target_value and self.target_value != 0:
            return (self.value / self.target_value) * 100
        return 0


class DashboardWidget(models.Model):
    """
    Dashboard widgets for displaying key metrics
    """
    class WidgetType(models.TextChoices):
        COUNTER = 'COUNTER', _('Counter')
        CHART = 'CHART', _('Chart')
        TABLE = 'TABLE', _('Table')
        PROGRESS = 'PROGRESS', _('Progress Bar')
        METRIC = 'METRIC', _('Metric')

    class ChartType(models.TextChoices):
        LINE = 'LINE', _('Line Chart')
        BAR = 'BAR', _('Bar Chart')
        PIE = 'PIE', _('Pie Chart')
        DONUT = 'DONUT', _('Donut Chart')
        AREA = 'AREA', _('Area Chart')

    name = models.CharField(_('widget name'), max_length=200)
    widget_type = models.CharField(_('widget type'), max_length=20, choices=WidgetType.choices)
    chart_type = models.CharField(_('chart type'), max_length=20, choices=ChartType.choices, blank=True)
    description = models.TextField(_('description'), blank=True)
    
    # Configuration
    data_source = models.CharField(_('data source'), max_length=100)
    query_parameters = models.JSONField(_('query parameters'), default=dict)
    refresh_interval = models.PositiveIntegerField(_('refresh interval minutes'), default=60)
    
    # Display settings
    position_x = models.PositiveIntegerField(_('position X'), default=0)
    position_y = models.PositiveIntegerField(_('position Y'), default=0)
    width = models.PositiveIntegerField(_('width'), default=1)
    height = models.PositiveIntegerField(_('height'), default=1)
    is_visible = models.BooleanField(_('visible'), default=True)
    
    # User preferences
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='dashboard_widgets'
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('dashboard widget')
        verbose_name_plural = _('dashboard widgets')
        ordering = ['position_y', 'position_x']

    def __str__(self):
        return f"{self.name} ({self.get_widget_type_display()})"


class ReportSchedule(models.Model):
    """
    Scheduled report generation
    """
    class ScheduleFrequency(models.TextChoices):
        DAILY = 'DAILY', _('Daily')
        WEEKLY = 'WEEKLY', _('Weekly')
        MONTHLY = 'MONTHLY', _('Monthly')
        QUARTERLY = 'QUARTERLY', _('Quarterly')
        YEARLY = 'YEARLY', _('Yearly')

    template = models.ForeignKey(
        ReportTemplate,
        on_delete=models.CASCADE,
        related_name='schedules'
    )
    name = models.CharField(_('schedule name'), max_length=200)
    frequency = models.CharField(_('frequency'), max_length=20, choices=ScheduleFrequency.choices)
    is_active = models.BooleanField(_('active'), default=True)
    
    # Schedule configuration
    start_date = models.DateField(_('start date'))
    end_date = models.DateField(_('end date'), blank=True, null=True)
    parameters = models.JSONField(_('parameters'), default=dict)
    
    # Recipients
    recipients = models.JSONField(_('recipients'), default=list)
    email_subject = models.CharField(_('email subject'), max_length=200, blank=True)
    email_body = models.TextField(_('email body'), blank=True)
    
    # User tracking
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='created_report_schedules'
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('updated at'), auto_now=True)
    
    # History tracking
    history = HistoricalRecords()

    class Meta:
        verbose_name = _('report schedule')
        verbose_name_plural = _('report schedules')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.template.name} ({self.get_frequency_display()})" 