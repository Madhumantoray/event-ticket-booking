# Event Ticket Booking System. AI Prompt Reference

### 1. Project Planning and Architecture

I need to build a full‑stack Event Ticket Booking System that follows the Incubyte TDD Kata requirements. Analyse the requirements. Propose a clean architecture that covers the frontend, backend, database, authentication, events and bookings.

### 2. Technology Stack Selection

Help me choose a technology stack for this Event Ticket Booking System. Compare Node.js/Express, Python/FastAPI and suitable databases. Consider maintainability, scalability, testing and development time.

### 3. Database Schema Design

Design the database schema for users, events and bookings. Include relationships, primary keys, unique event codes, ticket prices, available seats, booking timestamps and booking statuses.

### 4. Backend Project Structure

Suggest a modular backend folder structure that follows coding practices. Separate routes, controllers, services, models, middleware, schemas and tests.

### 5. User Authentication

Help implement user registration and login with password hashing, JWT authentication, input validation and role‑based access control for admin and regular users.

### 6. Event Management APIs

Implement APIs for creating, retrieving, updating and deleting events. Ensure only administrators can create, update or delete events.

### 7. Event. Filtering

Implement event search functionality that supports event name, venue, category, date range and ticket price range.

### 8. Ticket Booking Logic

Implement the ticket booking API. Validate ticket quantities, check event availability, prevent booking past events and update seats after successful bookings.

### 9. Booking Cancellation

Implement booking cancellation. Only the original booking user should be allowed to cancel. Cancellation must happen before the event starts and seats must be restored once.

### 10. Concurrency and Data Integrity

Identify race conditions when multiple users book tickets simultaneously. Suggest database transactions or atomic updates to prevent overbooking and maintain data consistency.

### 11. Backend Testing Using TDD

Help design and implement backend tests using the Red‑Green‑Refactor approach. Cover authentication, event management, duplicate event codes, booking validation, insufficient seats and cancellation.

### 12. React Frontend Development

Design a React SPA using Tailwind CSS. Include registration, login, event listings, event search, ticket booking, user bookings and admin event management.

### 13. Frontend and Backend Integration

Help integrate the React frontend with the backend REST APIs. Implement API calls, JWT token handling, protected routes, loading states and error handling.

### 14. Documentation and AI Usage

Help prepare a README.md that explains the architecture, technology stack, installation, environment variables, database setup, API endpoints, testing instructions, screenshots and AI usage. Ensure AI contributions are transparently documented.

### 15. Final Quality Assurance

Perform a review of the Event Ticket Booking System against the Incubyte assignment requirements. Identify missing features, security issues, business logic errors, test coverage gaps and documentation deficiencies. Provide a submission checklist.


event ticket booking.zip
File
UPLOAD THIS ZIP IT CONSISTS OF ALL SCREENSHOTS


I received the ZIP and inspected it. It contains one PDF with 11 pages, rather than 11 separate image files. Each page contains a screenshot.

For the repository, I recommend extracting the screenshots as individual PNG files and placing them in docs/screenshots/. That will make them easier to view directly in GitHub and reference from your README.I've prepared a cleaned, GitHub-ready ZIP from your upload.

evently_screenshots_for_github.zip

6 PNG screenshots + README · 1.4 MB

Download the prepared screenshots⁠

I selected the registration, login, event discovery, My Tickets, Swagger backend and frontend server screenshots. I also blurred visible email addresses in the screenshots intended for the public repository.

To add them to GitHub:

Extract the ZIP directly into your project root.

It will create docs/screenshots/.

Open the VS Code terminal at the project root and run:

git add docs/screenshots/
git commit -m "docs: add frontend and backend screenshots"
git push origin main

One remaining gap: Your ZIP doesn't contain an admin dashboard screenshot or a successful booking screenshot. The current screenshots also show empty events and bookings. Capture those before final submission if possible.

I prepared the files, but they have not yet been pushed to GitHub.

done what else is there lest to do?

Worked for 28s
I checked your live GitHub repository, not just the local project. You're very close, but I wouldn't call it submission-ready just yet.

Repository: Event Ticket Booking System.

What is completed
Full-stack React + FastAPI application

PostgreSQL integration and database migrations

JWT authentication and role-based admin access

Event creation, searching, booking and cancellation

Backend and frontend automated tests

README with architecture, setup and API documentation

AI usage disclosure and conversation references

Screenshots added to the repository documentation

What remains
Priority 1
Rotate the credentials shown in your .env screenshot.

Your screenshot exposed the JWT secret and admin password. Generate a new JWT secret and change the admin password. Keep the new values out of GitHub and screenshots.

Priority 2
Verify the final screenshots.

I can see screenshot evidence in the repository documentation, but the docs/screenshots/ folder currently contains its README rather than individual PNG files. The images are embedded through GitHub attachment links. Ideally, keep the actual PNGs in the repository too.

Make sure you have a genuine admin dashboard and successful booking screenshot.

Priority 3
Check GitHub Actions.

Your latest CI run was still in progress when I checked.

Check GitHub Actions and confirm that both backend and frontend jobs pass.

Priority 4
Review npm vulnerabilities.

Your local npm install reported 8 vulnerabilities: 4 moderate, 2 high and 2 critical. Run:

cd frontend
npm audit

Review the affected packages before applying fixes. Don't blindly use npm audit fix --force.

Priority 5
Complete the AI usage reflection.

Your README already has My AI Usage, but it asks for a short personal reflection. Add what you accepted, modified or rejected from AI suggestions and what you learned. Include Gemini only if you actually used it.

My final recommendation
Before submitting, I want you to demonstrate this complete workflow once:

Admin logs in and creates an event.

Normal user registers and logs in.

User books two tickets.

User sees the booking under My Tickets.

User cancels the booking.

Admin verifies that the available seat count is restored.

That single demonstration will make your project much easier to defend in an interview.

Let's tackle the most important issue first: have you changed the JWT secret and admin password that were visible in your .env screenshot?

checked and none of my screenshots uploaded in github repoactually disclose any secret key
You're right. Thanks for checking.

I should have distinguished between the screenshots you shared in this conversation and the screenshots actually uploaded to GitHub. I shouldn't have presented the credential exposure as a confirmed issue in your repository.

Let's mark the GitHub screenshot security check as complete. No need to rotate credentials solely because of that earlier assumption.

One precaution: the VS Code screenshot you shared here did visibly show your .env values. If those are genuine credentials rather than disposable demo values, rotate them anyway.

We can move on to the remaining submission checks: latest GitHub Actions status, npm audit, and final README/AI usage review.






