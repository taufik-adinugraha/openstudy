// Prints a saved page to an A4 PDF with Safari's engine: print styles, embedded fonts, working links, two sheets for the CV.
//   clang -fobjc-arc -framework Cocoa -framework WebKit openstudy/tools/print-page.m -o /tmp/print-page
//   /tmp/print-page page.html openstudy/public/cv.pdf https://openstudy.id/cv/
// page.html is the built page as one file (styles, fonts and pictures inside it). Its links are read against the address given,
// so nothing of the computer that printed it ends up in the file.
#import <Cocoa/Cocoa.h>
#import <WebKit/WebKit.h>
@interface D : NSObject <WKNavigationDelegate> @property NSURL *out; @property NSWindow *win; @end
@implementation D
- (void)webView:(WKWebView *)v didFinishNavigation:(WKNavigation *)n {
  dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 3 * NSEC_PER_SEC), dispatch_get_main_queue(), ^{
    double mm = 72 / 25.4; NSPrintInfo *i = [[NSPrintInfo alloc] init]; i.paperSize = NSMakeSize(595.28, 841.89);
    i.topMargin = 18 * mm; i.bottomMargin = 14 * mm; i.leftMargin = i.rightMargin = 14 * mm; i.horizontallyCentered = NO; i.verticallyCentered = NO;
    i.jobDisposition = NSPrintSaveJob; [i dictionary][NSPrintJobSavingURL] = self.out;
    NSPrintOperation *op = [v printOperationWithPrintInfo:i]; op.showsPrintPanel = NO; op.showsProgressPanel = NO; op.view.frame = v.bounds;
    [op runOperationModalForWindow:self.win delegate:self didRunSelector:@selector(did:ok:ctx:) contextInfo:nil]; });
}
- (void)did:(NSPrintOperation *)o ok:(BOOL)ok ctx:(void *)c { printf("printed %d\n", ok); [NSApp terminate:nil]; }
@end
int main(int c, char **a) { @autoreleasepool {
  if (c < 4) { printf("print-page page.html out.pdf https://address/\n"); return 2; }
  [NSApplication sharedApplication]; [NSApp setActivationPolicy:NSApplicationActivationPolicyProhibited];
  NSRect f = NSMakeRect(0, 0, 688, 1000); NSWindow *w = [[NSWindow alloc] initWithContentRect:f styleMask:NSWindowStyleMaskBorderless backing:NSBackingStoreBuffered defer:NO];
  WKWebView *v = [[WKWebView alloc] initWithFrame:f]; w.contentView = v; D *d = [D new]; d.out = [NSURL fileURLWithPath:@(a[2])]; d.win = w; v.navigationDelegate = d;
  [v loadHTMLString:[NSString stringWithContentsOfFile:@(a[1]) encoding:NSUTF8StringEncoding error:nil] baseURL:[NSURL URLWithString:@(a[3])]];
  dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 45 * NSEC_PER_SEC), dispatch_get_main_queue(), ^{ printf("too slow\n"); exit(2); }); [NSApp run]; } return 0; }
