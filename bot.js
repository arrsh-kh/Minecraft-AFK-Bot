const mineflayer = require('mineflayer');
const config = require('./config.json');

const STEP_INTERVAL = 1500;
const JUMP_DURATION = 500;

function createBot(username) {
  const bot = mineflayer.createBot({
    host: config.serverHost,
    port: config.serverPort,
    username: username,
    version: config.version, 
    auth: 'offline',
    viewDistance: config.botChunk,
    // Add this line to increase the timeout limit to 2 minutes
    checkTimeoutInterval: 120000 
  });

  let movementPhase = 0;

  bot.once('spawn', () => {
    setTimeout(() => {
      bot.setControlState('sneak', true);
      console.log(`✅ ${username} is Ready!`);
    }, 3000);

    setTimeout(movementCycle, STEP_INTERVAL);
  });

  function movementCycle() {
    if (!bot.entity) return;

    // Randomly look around to trick Anti-AFK plugins
    const randomYaw = Math.random() * Math.PI * 2; 
    const randomPitch = (Math.random() - 0.5) * Math.PI; 
    bot.look(randomYaw, randomPitch);

    switch (movementPhase) {
      case 0:
        bot.setControlState('forward', true);
        bot.setControlState('back', false);
        bot.setControlState('jump', false);
        break;
      case 1:
        bot.setControlState('forward', false);
        bot.setControlState('back', true);
        bot.setControlState('jump', false);
        break;
      case 2:
        bot.setControlState('forward', false);
        bot.setControlState('back', false);
        bot.setControlState('jump', true);
        setTimeout(() => {
          bot.setControlState('jump', false);
        }, JUMP_DURATION);
        break;
      case 3:
        bot.setControlState('forward', false);
        bot.setControlState('back', false);
        bot.setControlState('jump', false);
        break;
    }

    movementPhase = (movementPhase + 1) % 4;
    setTimeout(movementCycle, STEP_INTERVAL);
  }

  bot.on('kicked', (reason) => {
    console.log(`🥾 ${username} was kicked. Reason: ${JSON.stringify(reason)}`);
  });

  bot.on('error', (err) => {
    // This will now only trigger if 120 seconds pass without a ping
    console.error(`⚠️ Error with ${username}:`, err.message);
  });
  
  bot.on('end', (reason) => {
    console.log(`⛔️ ${username} Disconnected! (${reason})`);
  });
}

config.botUsernames.forEach((username, index) => {
  setTimeout(() => {
    console.log(`⏳ Attempting to connect ${username}...`);
    createBot(username);
  }, index * 10000); 
});
