package com.makeautomatic.app.data.api

import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.Path

interface MakeAutomaticApi {
    @POST("auth/login")
    suspend fun login(@Body payload: LoginRequestDto): TokenResponseDto

    @POST("auth/refresh")
    suspend fun refresh(@Body payload: RefreshRequestDto): TokenResponseDto

    @GET("me")
    suspend fun me(): MeDto

    @GET("devices")
    suspend fun devices(): List<DeviceDto>

    @GET("devices/{id}/telemetry")
    suspend fun deviceTelemetry(@Path("id") id: String): List<TelemetryDto>

    @POST("devices/{id}/commands")
    suspend fun sendCommand(@Path("id") id: String, @Body payload: CommandRequestDto)

    @GET("lab/tests")
    suspend fun labTests(): List<LabTestDto>

    @GET("tickets")
    suspend fun tickets(): List<TicketDto>
}
