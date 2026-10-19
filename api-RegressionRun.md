Regression Run
python -m pytest tests/ -v -rxX -rs --tb=short --html=reports/full_regression_report.html --self-contained-html --junitxml=reports/full_regression.xml

Settings Service
python -m pytest tests/settings_service/ -v -rxX --tb=short --html=reports/settings_service_report.html --self-contained-html --junitxml=reports/settings_service_regression.xml

Order Service
python -m pytest tests/order_service/ -v -rxX --tb=short --html=reports/order_service_report.html --self-contained-html --junitxml=reports/order_service_regression.xml


Inventory Service
python -m pytest tests/inventory_service/ -v -rxX --tb=short --html=reports/inventory_service_report.html --self-contained-html --junitxml=reports/inventory_service_regression.xml


Event Service
python -m pytest tests/event_service/ -v -rxX --tb=short --html=reports/event_service_report.html --self-contained-html --junitxml=reports/event_service_regression.xml

Employee Service
python -m pytest tests/employee_service/ -v -rxX --tb=short --html=reports/employee_service_report.html --self-contained-html --junitxml=reports/employee_service_regression.xml


BulkPro Service
python -m pytest tests/bulkpro_service/ -v -rxX --tb=short --html=reports/bulkpro_service_report.html --self-contained-html --junitxml=reports/bulkpro_service_regression.xml

Tenant Service
python -m pytest tests/tenant_service/ -v -rxX --tb=short --html=reports/tenant_service_report.html --self-contained-html --junitxml=reports/tenant_service_regression.xml
