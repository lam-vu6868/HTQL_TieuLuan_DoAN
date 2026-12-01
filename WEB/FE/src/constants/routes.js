export const ROUTES = Object.freeze({
  ROOT: "/",
  LOGIN: "/login",
  FORBIDDEN: "/403",

  STUDENT: {
    HOME: "/student",
    REGISTRATIONS: "/student/registrations",
    GROUP: "/student/group",
    SUBMISSIONS: "/student/submissions",
    RESULT: "/student/result",
  },
  LECTURER: {
    HOME: "/lecturer",
    REGISTRATIONS: "/lecturer/registrations",
    SUBMISSIONS: "/lecturer/submissions",
    MILESTONES: "/lecturer/milestones",
  },
  MANAGER: {
    HOME: "/manager",
    STATISTICS: "/manager/statistics",
  },
});
