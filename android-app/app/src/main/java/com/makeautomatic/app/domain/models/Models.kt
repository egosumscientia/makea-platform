package com.makeautomatic.app.domain.models

import kotlinx.serialization.Serializable

@Serializable
data class AuthTokens(
    val accessToken: String,
    val refreshToken: String,
)

@Serializable
data class UserProfile(
    val id: String,
    val email: String,
    val fullName: String?,
    val roles: List<String>,
)

@Serializable
data class DashboardKpis(
    val onlineDevices: Int,
    val offlineDevices: Int,
    val warningDevices: Int,
    val lastAlerts: Int,
)

@Serializable
data class Device(
    val id: String,
    val projectId: String,
    val name: String,
    val serialNumber: String,
    val type: String,
    val status: String,
)

@Serializable
data class TelemetryPoint(
    val id: String,
    val ts: String,
    val status: String,
    val metrics: Map<String, Double>,
)

@Serializable
data class CommandRequest(
    val commandType: String,
    val payload: Map<String, String> = emptyMap(),
)

@Serializable
data class LabMeasurement(
    val name: String,
    val unit: String?,
    val value: Double,
    val sequence: Int,
)

@Serializable
data class LabTest(
    val id: String,
    val projectId: String,
    val testType: String,
    val instrument: String,
    val notes: String?,
    val testedAt: String,
    val measurements: List<LabMeasurement>,
)

@Serializable
data class Ticket(
    val id: String,
    val projectId: String,
    val deviceId: String?,
    val title: String,
    val description: String,
    val status: String,
    val priority: String,
)
