#import <Cocoa/Cocoa.h>
#import <FlutterMacOS/FlutterMacOS.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>

@interface PsycheDelegate : FlutterAppDelegate
@property(strong) NSWindow *desk;
@property(strong) FlutterMethodChannel *panel;
@end

@implementation PsycheDelegate
- (void)applicationDidFinishLaunching:(NSNotification *)event {
    NSApp.applicationIconImage = [NSImage imageWithSize:NSMakeSize(512,512) flipped:NO drawingHandler:^BOOL(NSRect rect) {
        [[NSColor colorWithSRGBRed:0.094 green:0.235 blue:0.212 alpha:1] setFill];
        [[NSBezierPath bezierPathWithRoundedRect:NSInsetRect(rect,40,40) xRadius:95 yRadius:95] fill];
        [[NSColor colorWithSRGBRed:0.94 green:0.80 blue:0.62 alpha:1] set];
        NSAffineTransform *turn = NSAffineTransform.transform;
        [turn translateXBy:256 yBy:256];
        [turn concat];
        NSAffineTransform *rotate = NSAffineTransform.transform;
        [rotate rotateByDegrees:45];
        NSBezierPath *petal = [NSBezierPath bezierPathWithOvalInRect:NSMakeRect(-52,-51,104,210)];
        petal.lineWidth = 12;
        for (int i=0; i<8; i++) { [petal stroke]; [rotate concat]; }
        [[NSBezierPath bezierPathWithOvalInRect:NSMakeRect(-30,-30,60,60)] fill];
        return YES;
    }];
    NSBundle *bundle = [NSBundle bundleWithPath:[NSBundle.mainBundle.privateFrameworksPath stringByAppendingPathComponent:@"App.framework"]];
    FlutterDartProject *project = [[FlutterDartProject alloc] initWithPrecompiledDartBundle:bundle];
    FlutterViewController *vc = [[FlutterViewController alloc] initWithProject:project];
    NSRect visible = NSScreen.mainScreen.visibleFrame;
    self.desk = [[NSWindow alloc] initWithContentRect:NSMakeRect(0,0,MIN(1220,visible.size.width-40),MIN(810,visible.size.height-60))
        styleMask:NSWindowStyleMaskTitled | NSWindowStyleMaskClosable | NSWindowStyleMaskMiniaturizable | NSWindowStyleMaskResizable
        backing:NSBackingStoreBuffered defer:NO];
    self.desk.title = @"AI Psyche";
    self.desk.releasedWhenClosed = NO;
    NSRect initialFrame = self.desk.frame;
    self.desk.contentViewController = vc;
    [self.desk setFrame:initialFrame display:NO];
    self.desk.contentMinSize = NSMakeSize(870,580);
    [self.desk center];
    [self.desk setFrameAutosaveName:@"PsycheDesk"];
    self.mainFlutterWindow = self.desk;
    self.panel = [FlutterMethodChannel methodChannelWithName:@"psyche/desktop" binaryMessenger:vc.engine.binaryMessenger];
    [self.panel setMethodCallHandler:^(FlutterMethodCall *call, FlutterResult done) {
        if ([call.method isEqualToString:@"pick"]) {
            NSOpenPanel *p = NSOpenPanel.openPanel;
            p.allowedContentTypes = @[UTTypeZIP,UTTypeJSON];
            p.allowsMultipleSelection = NO;
            p.canChooseDirectories = NO;
            p.message = @"ChatGPT · ZIP / JSON";
            [p beginSheetModalForWindow:NSApp.keyWindow completionHandler:^(NSModalResponse result) {
                done(result == NSModalResponseOK ? p.URL.path : nil);
            }];
        } else if ([call.method isEqualToString:@"open"]) {
            NSURL *url = [NSURL fileURLWithPath:call.arguments];
            done(@([NSWorkspace.sharedWorkspace openURL:url]));
        } else { done(FlutterMethodNotImplemented); }
    }];
    [self.desk makeKeyAndOrderFront:nil];
    [NSApp activateIgnoringOtherApps:YES];
}
- (BOOL)applicationShouldTerminateAfterLastWindowClosed:(NSApplication *)app { return YES; }
@end

int main(int argc, const char *argv[]) {
    @autoreleasepool {
        NSApplication *app = NSApplication.sharedApplication;
        [app setActivationPolicy:NSApplicationActivationPolicyRegular];
        PsycheDelegate *delegate __attribute__((objc_precise_lifetime)) = [PsycheDelegate new];
        app.delegate = delegate;
        NSMenu *bar = [NSMenu new];
        NSMenu *menu = [[NSMenu alloc] initWithTitle:@"AI Psyche"];
        [menu addItemWithTitle:@"À propos d’AI Psyche" action:@selector(orderFrontStandardAboutPanel:) keyEquivalent:@""];
        [menu addItem:NSMenuItem.separatorItem];
        [menu addItemWithTitle:@"Masquer AI Psyche" action:@selector(hide:) keyEquivalent:@"h"];
        [menu addItemWithTitle:@"Quitter AI Psyche" action:@selector(terminate:) keyEquivalent:@"q"];
        [bar addItemWithTitle:@"" action:nil keyEquivalent:@""].submenu = menu;
        NSMenu *edit = [[NSMenu alloc] initWithTitle:@"Édition"];
        [edit addItemWithTitle:@"Annuler" action:@selector(undo:) keyEquivalent:@"z"];
        [edit addItemWithTitle:@"Couper" action:@selector(cut:) keyEquivalent:@"x"];
        [edit addItemWithTitle:@"Copier" action:@selector(copy:) keyEquivalent:@"c"];
        [edit addItemWithTitle:@"Coller" action:@selector(paste:) keyEquivalent:@"v"];
        [edit addItemWithTitle:@"Tout sélectionner" action:@selector(selectAll:) keyEquivalent:@"a"];
        [bar addItemWithTitle:@"Édition" action:nil keyEquivalent:@""].submenu = edit;
        app.mainMenu = bar;
        [app run];
    }
    return 0;
}
