package justfatlard.player_detector.gametest;

import justfatlard.pandorical.gametest.CreativePlacing;
import justfatlard.pandorical.gametest.Smoke;
import justfatlard.player_detector.Main;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Items;

/**
 * The player detector sits in Redstone Blocks straight after the heavy weighted pressure plate, the
 * last of the plates it is stood on like, not in a tab of its own.
 */
public final class CreativeTabPlacing implements FabricClientGameTest {
	private static final String MOD_ID = "player-detector-justfatlard";

	@Override
	public void runTest(ClientGameTestContext context) {
		Smoke.run(context, MOD_ID, session -> CreativePlacing.check(session, MOD_ID)
			.after(CreativeModeTabs.REDSTONE_BLOCKS, Items.HEAVY_WEIGHTED_PRESSURE_PLATE, Main.PLAYER_DETECTOR_BLOCK)
			.verify());
		System.out.println("[player-detector test] PASSED CreativeTabPlacing");
	}
}
