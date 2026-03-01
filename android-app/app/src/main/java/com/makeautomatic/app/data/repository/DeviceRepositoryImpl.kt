package com.makeautomatic.app.data.repository

import com.makeautomatic.app.data.api.CommandRequestDto
import com.makeautomatic.app.data.api.MakeAutomaticApi
import com.makeautomatic.app.data.local.DeviceCacheEntity
import com.makeautomatic.app.data.local.MakeAutomaticDatabase
import com.makeautomatic.app.domain.models.CommandRequest
import com.makeautomatic.app.domain.models.Device
import com.makeautomatic.app.domain.models.TelemetryPoint
import com.makeautomatic.app.domain.repository.DeviceRepository
import javax.inject.Inject

class DeviceRepositoryImpl @Inject constructor(
    private val api: MakeAutomaticApi,
    database: MakeAutomaticDatabase,
) : DeviceRepository {
    private val cacheDao = database.deviceCacheDao()

    override suspend fun listDevices(): List<Device> {
        val devices = api.devices().map {
            Device(
                id = it.id,
                projectId = it.projectId,
                name = it.name,
                serialNumber = it.serialNumber,
                type = it.type,
                status = it.status,
            )
        }
        cacheDao.upsertAll(devices.map { d -> DeviceCacheEntity(d.id, d.name, d.status, d.type) })
        return devices
    }

    override suspend fun getDeviceTelemetry(deviceId: String): List<TelemetryPoint> {
        return api.deviceTelemetry(deviceId).map {
            TelemetryPoint(
                id = it.id,
                ts = it.ts,
                status = it.status,
                metrics = it.metrics,
            )
        }
    }

    override suspend fun sendCommand(deviceId: String, command: CommandRequest) {
        api.sendCommand(deviceId, CommandRequestDto(command.commandType, command.payload))
    }
}
