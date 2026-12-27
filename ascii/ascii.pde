import processing.video.*;

Movie video;
PImage lastFrame;

boolean glitchMode = false;
int glitchInterval = 10;

int stutterDuration = 2;
int stutterTimer = 0;
float[] recentTimestamps;
int bufferSize = 30;

boolean frameBounceMode = false;
int bounceDuration = 0;
int bounceTimer = 0;
float timestampA = -1;
float timestampB = -1;
int bounceFrameSpacing = 2;

int maxFrames = 20 * 25;
int frameCounter = 0;

boolean needsRotation = false;

void setup() {
  size(540, 960);

  recentTimestamps = new float[bufferSize];
  for (int i = 0; i < bufferSize; i++) {
    recentTimestamps[i] = -1;
  }

  if (!new File(dataPath("input.mp4")).isFile()) {
    println("Não achei o vídeo: " + dataPath("input.mp4"));
    exit();
    return;
  }
  video = new Movie(this, "input.mp4");
  video.loop();
  video.volume(0);

  textFont(createFont("Courier New Bold", 28));
  textAlign(CENTER, CENTER);
  frameRate(25);
  colorMode(HSB, 360, 100, 100);
}

void movieEvent(Movie m) {
  m.read();

  needsRotation = video.width > video.height;

  for (int i = recentTimestamps.length - 1; i > 0; i--) {
    recentTimestamps[i] = recentTimestamps[i - 1];
  }
  recentTimestamps[0] = video.time();

  lastFrame = m.get();
}

void draw() {
  if (video == null || lastFrame == null) {
    background(0);
    return;
  }

  if (video.time() >= video.duration() - 0.05) {
    video.jump(0);
  }

  if (frameCount % glitchInterval == 0 && !frameBounceMode) {
    glitchMode = !glitchMode;

    if (glitchMode) {
      int choice = int(random(5));
      if (choice == 0) {
        stutterTimer = stutterDuration;
      } else if (choice == 1) {
        int backIndex = int(random(8, min(bufferSize, 15)));
        float t = recentTimestamps[backIndex];
        if (t >= 0) video.jump(t);
      } else if (choice == 2) {
        float futureTime = video.time() + random(0.1, 0.4);
        if (futureTime > video.duration()) futureTime = futureTime % video.duration();
        video.jump(futureTime);
      } else if (choice == 3) {
        int index = int(random(8, min(bufferSize - 2, 15)));
        timestampA = recentTimestamps[index];
        timestampB = timestampA + random(0.03, 0.05);

        if (timestampA >= 0 && timestampB < video.duration()) {
          frameBounceMode = true;
          bounceDuration = int(random(8, 16));
          bounceTimer = 0;
        }
      }
    }
  }

  if (frameBounceMode) {
    if (bounceTimer >= bounceDuration) {
      frameBounceMode = false;
    } else {
      if (bounceTimer % bounceFrameSpacing == 0) {
        float jumpTo = (bounceTimer / bounceFrameSpacing) % 2 == 0 ? timestampA : timestampB;
        video.jump(jumpTo);
      }
      bounceTimer++;
    }
  }

  background(0);

  if ((glitchMode && stutterTimer > 0)) {
    stutterTimer--;
    if (lastFrame != null) {
      drawVideoConditionalRotation(lastFrame);
    }
  } else if (glitchMode || frameBounceMode) {
    applySwimsuitAscii(video);
  } else {
    drawVideoConditionalRotation(video);
  }

  if (frameCounter < maxFrames) {
    saveFrame("frames/frame-####.png");
    frameCounter++;
  } else if (frameCounter == maxFrames) {
    println("Pronto: " + maxFrames + " quadros salvos em " + sketchPath("frames"));
    frameCounter++;
    exit();
  }
}

void drawVideoConditionalRotation(PImage img) {
  pushMatrix();
  translate(width / 2, height / 2);
  imageMode(CENTER);

  float scaleFactor;
  float w, h;

  if (needsRotation) {
    rotate(HALF_PI);
    scaleFactor = (float) width / img.height;
    w = img.width * scaleFactor;
    h = img.height * scaleFactor;
  } else {
    scaleFactor = (float) height / img.height;
    w = img.width * scaleFactor;
    h = img.height * scaleFactor;
  }

  image(img, 0, 0, w, h);
  popMatrix();
}

void applySwimsuitAscii(PImage frame) {
  frame.loadPixels();
  textSize(12);
  textAlign(CENTER, CENTER);
  fill(255);

  int spacing = max(1, round(min(frame.width, frame.height) / 65.0));

  for (int y = 0; y < frame.height; y += spacing) {
    for (int x = 0; x < frame.width; x += spacing) {
      int loc = x + y * frame.width;
      if (loc >= frame.pixels.length) continue;

      color c = frame.pixels[loc];
      float h = hue(c);
      float s = saturation(c);
      float b = brightness(c);

      boolean isSkin = h > 15 && h < 50 && s > 20 && s < 70 && b > 20 && b < 65;

      if (isSkin) {
        char ch = char(int(random(33, 126)));

        float screenX, screenY;
        if (needsRotation) {
          screenX = width - map(y, 0, frame.height, 0, width);
          screenY = map(x, 0, frame.width, 0, height);
        } else {
          screenX = map(x, 0, frame.width, 0, width);
          screenY = map(y, 0, frame.height, 0, height);
        }

        text(ch, screenX, screenY);
      }
    }
  }
}
