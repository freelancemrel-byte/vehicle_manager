from django.db import models

# Create your models here.
class Vehicle(models.Model):
    name = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    manufacturer = models.CharField(max_length=100)
    year = models.PositiveIntegerField()
    vin = models.CharField(max_length=17, unique=True)
    license_plate = models.CharField(max_length=10, unique=True)
    color = models.CharField(max_length=50)
    mileage = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        permissions = [
            ("can_add_vehicle", "Can add vehicle"),
            ("can_change_vehicle", "Can change vehicle"),
            ("can_delete_vehicle", "Can delete vehicle"),
            ("can_view_vehicle", "Can view vehicle"),
        ]

    def __str__(self):
        return f"{self.name} ({self.license_plate})"

class VehicleAssignment(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('vehicle', 'user')
        permissions = [
            ("can_assign_vehicle", "Can assign vehicle to user"),
            ("can_unassign_vehicle", "Can unassign vehicle from user"),
        ]

    def __str__(self):
        return f"{self.vehicle.name} assigned to {self.user.email}"


class VehicleMaintenance(models.Model):
    choices = [
        ("major","Major"),
        ("minor","Minor"),
    ]
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    maintenance_type = models.CharField(max_length=100, choices=choices,default="minor")
    maintenance_date = models.DateField()
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        permissions = [
            ("can_add_maintenance", "Can add vehicle maintenance record"),
            ("can_change_maintenance", "Can change vehicle maintenance record"),
            ("can_delete_maintenance", "Can delete vehicle maintenance record"),
            ("can_view_maintenance", "Can view vehicle maintenance record"),
        ]

    def __str__(self):
        return f"{self.maintenance_type} for {self.vehicle.name} on {self.maintenance_date}"
class VehicleMaintenanceItem(models.Model):
    maintenance = models.ForeignKey(VehicleMaintenance, on_delete=models.CASCADE, related_name='items')
    items = models.ForeignKey('inventories.Product', on_delete=models.CASCADE)
    class Meta:
        permissions = [
            ("can_add_maintenance_item", "Can add vehicle maintenance item"),
            ("can_change_maintenance_item", "Can change vehicle maintenance item"),
            ("can_delete_maintenance_item", "Can delete vehicle maintenance item"),
            ("can_view_maintenance_item", "Can view vehicle maintenance item"),
        ]

    def __str__(self):
        return f"{self.item_name} for {self.maintenance.vehicle.name} on {self.maintenance.maintenance_date}"

class VehicleExpense(models.Model):
    choices = [
        ("fuel","Fuel"),
        ("repair","Repair"),
        ("insurance","Insurance"),
        ("tax","Tax"),
        ("other","Other"),
    ]
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    expense_type = models.CharField(max_length=100, choices=choices,default="fuel")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    odometer_reading = models.PositiveIntegerField()
    expense_date = models.DateField()
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    bill_image = models.ImageField(upload_to='vehicle_expense_bills/', blank=True, null=True)

    class Meta:
        permissions = [
            ("can_add_expense", "Can add vehicle expense record"),
            ("can_change_expense", "Can change vehicle expense record"),
            ("can_delete_expense", "Can delete vehicle expense record"),
            ("can_view_expense", "Can view vehicle expense record"),
        ]

    def __str__(self):
        return f"{self.expense_type} for {self.vehicle.name} on {self.expense_date}"