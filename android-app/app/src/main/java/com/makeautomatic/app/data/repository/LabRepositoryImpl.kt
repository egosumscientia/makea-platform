package com.makeautomatic.app.data.repository

import com.makeautomatic.app.data.api.MakeAutomaticApi
import com.makeautomatic.app.domain.models.LabMeasurement
import com.makeautomatic.app.domain.models.LabTest
import com.makeautomatic.app.domain.repository.LabRepository
import javax.inject.Inject

class LabRepositoryImpl @Inject constructor(
    private val api: MakeAutomaticApi,
) : LabRepository {
    override suspend fun listLabTests(): List<LabTest> {
        return api.labTests().map { test ->
            LabTest(
                id = test.id,
                projectId = test.projectId,
                testType = test.testType,
                instrument = test.instrument,
                notes = test.notes,
                testedAt = test.testedAt,
                measurements = test.measurements.map { m ->
                    LabMeasurement(m.name, m.unit, m.value, m.sequence)
                },
            )
        }
    }
}
