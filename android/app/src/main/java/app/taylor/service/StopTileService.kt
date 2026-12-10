package app.taylor.service

import android.service.quicksettings.Tile
import android.service.quicksettings.TileService
import app.taylor.Taylor

/** The Stop Taylor tile in quick settings. */
class StopTileService : TileService() {
    override fun onStartListening() {
        qsTile?.let { it.state = Tile.STATE_ACTIVE; it.updateTile() }
    }
    override fun onClick() { Taylor.stop("tile") }
}
