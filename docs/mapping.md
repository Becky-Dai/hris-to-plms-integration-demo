# Data Mapping

| Frappe HR Field | Mock Acorn Field | Transformation |
|---|---|---|
| name | external_user_id | direct mapping |
| employee_name | full_name | direct mapping |
| company_email | email | lowercase + validation |
| designation | role | direct mapping |
| department | department | direct mapping |
| date_of_joining | onboarding_start_date | direct mapping |
| status | active | Active → true |