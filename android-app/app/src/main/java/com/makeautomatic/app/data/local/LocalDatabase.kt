package com.makeautomatic.app.data.local

import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.RoomDatabase
import kotlinx.coroutines.flow.Flow

@Entity(tableName = "device_cache")
data class DeviceCacheEntity(
    @PrimaryKey val id: String,
    val name: String,
    val status: String,
    val type: String,
)

@Dao
interface DeviceCacheDao {
    @Query("SELECT * FROM device_cache")
    fun observeAll(): Flow<List<DeviceCacheEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertAll(items: List<DeviceCacheEntity>)

    @Query("DELETE FROM device_cache")
    suspend fun clearAll()
}

@Database(entities = [DeviceCacheEntity::class], version = 1, exportSchema = false)
abstract class MakeAutomaticDatabase : RoomDatabase() {
    abstract fun deviceCacheDao(): DeviceCacheDao
}
