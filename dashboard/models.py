from django.db import models


class DailyWarehouseSnapshot(models.Model):
    snapshot_date = models.DateField(unique=True)
    occupied_locations = models.PositiveSmallIntegerField()
    free_locations = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["snapshot_date"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(occupied_locations__lte=24),
                name="snapshot_occupied_max_24",
            ),
            models.CheckConstraint(
                condition=models.Q(free_locations__lte=24),
                name="snapshot_free_max_24",
            ),
        ]

    def __str__(self):
        return (
            f"{self.snapshot_date}: "
            f"{self.occupied_locations} occupied, "
            f"{self.free_locations} free"
        )
