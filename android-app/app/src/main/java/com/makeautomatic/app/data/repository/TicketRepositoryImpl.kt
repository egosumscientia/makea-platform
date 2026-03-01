package com.makeautomatic.app.data.repository

import com.makeautomatic.app.data.api.MakeAutomaticApi
import com.makeautomatic.app.domain.models.Ticket
import com.makeautomatic.app.domain.repository.TicketRepository
import javax.inject.Inject

class TicketRepositoryImpl @Inject constructor(
    private val api: MakeAutomaticApi,
) : TicketRepository {
    override suspend fun listTickets(): List<Ticket> {
        return api.tickets().map {
            Ticket(
                id = it.id,
                projectId = it.projectId,
                deviceId = it.deviceId,
                title = it.title,
                description = it.description,
                status = it.status,
                priority = it.priority,
            )
        }
    }
}
