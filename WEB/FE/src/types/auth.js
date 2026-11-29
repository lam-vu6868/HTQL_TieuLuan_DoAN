/**
 * Các typedef này chỉ để VS Code gợi ý code, không chạy lúc runtime.
 * Khớp với app/schemas/auth.py và app/schemas/response.py của BE.
 */

/**
 * @typedef {"MANAGER" | "LECTURER" | "STUDENT"} Role
 */

/**
 * @typedef {Object} Account
 * @property {number} id
 * @property {string} email
 * @property {Role} role
 */

/**
 * `data` của /auth/login và /auth/refresh
 * @typedef {Object} AuthData
 * @property {string} access_token
 * @property {string} token_type
 * @property {number} expires_in  Số giây
 * @property {Account} account
 */

/**
 * @typedef {Object} LoginRequest
 * @property {string} email
 * @property {string} password
 */

/**
 * Khuôn response chung của BE
 * @template T
 * @typedef {Object} AppResponse
 * @property {boolean} success
 * @property {string} message
 * @property {T | null} data
 * @property {string | null} error_code
 */

/**
 * Trạng thái khởi động của auth store
 * @typedef {"idle" | "loading" | "authenticated" | "unauthenticated"} AuthStatus
 */

export {};