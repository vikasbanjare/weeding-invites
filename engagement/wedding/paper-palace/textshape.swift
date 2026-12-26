// Turns Hindi text into clean outlines (with correct joining) for Blender. usage: textshape text.json out.json
import AppKit
let src=try! JSONSerialization.jsonObject(with:Data(contentsOf:URL(fileURLWithPath:CommandLine.arguments[1]))) as! [String:[[Any]]]
var out=[String:Any]()
for (page,lines) in src { var L=[[String:Any]]()
  for l in lines { let s=l[0] as! String, f=CTFontCreateWithName((l[1] as! String) as CFString,1000,nil), size=(l[2] as! NSNumber).doubleValue
    let line=CTLineCreateWithAttributedString(NSAttributedString(string:s,attributes:[NSAttributedString.Key(kCTFontAttributeName as String):f])); let path=CGMutablePath()
    for r in CTLineGetGlyphRuns(line) as! [CTRun] { let n=CTRunGetGlyphCount(r); var g=[CGGlyph](repeating:0,count:n), p=[CGPoint](repeating:.zero,count:n); CTRunGetGlyphs(r,CFRange(),&g); CTRunGetPositions(r,CFRange(),&p); let rf=(CTRunGetAttributes(r) as NSDictionary)[kCTFontAttributeName as String] as! CTFont; for i in 0..<n { if let q=CTFontCreatePathForGlyph(rf,g[i],nil) { path.addPath(q,transform:CGAffineTransform(translationX:p[i].x,y:p[i].y)) } } }
    let u=path.normalized(using:.winding); var C=[[[Double]]](), c=[[Double]](); var last=CGPoint.zero
    u.applyWithBlock { e in let e=e.pointee, P=e.points; func add(_ q:CGPoint){ c.append([Double(q.x)/1000*size,Double(q.y)/1000*size]); last=q }
      switch e.type { case .moveToPoint: if c.count>2 { C.append(c) }; c=[]; add(P[0]); case .addLineToPoint: add(P[0])
        case .addQuadCurveToPoint: let a=last,b=P[0],d=P[1]; for k in 1...7 { let t=CGFloat(k)/7,m=1-t; add(CGPoint(x:m*m*a.x+2*m*t*b.x+t*t*d.x,y:m*m*a.y+2*m*t*b.y+t*t*d.y)) }; last=d
        case .addCurveToPoint: let a=last,b=P[0],d=P[1],z=P[2]; for k in 1...8 { let t=CGFloat(k)/8,m=1-t; add(CGPoint(x:m*m*m*a.x+3*m*m*t*b.x+3*m*t*t*d.x+t*t*t*z.x,y:m*m*m*a.y+3*m*m*t*b.y+3*m*t*t*d.y+t*t*t*z.y)) }; last=z
        case .closeSubpath: if c.count>2 { C.append(c) }; c=[]
        @unknown default: break } }
    if c.count>2 { C.append(c) }; let b=u.boundingBoxOfPath; L.append(["text":s,"color":l[3],"size":size,"x0":Double(b.minX)/1000*size,"x1":Double(b.maxX)/1000*size,"y0":Double(b.minY)/1000*size,"y1":Double(b.maxY)/1000*size,"c":C]); print(page,s,"width",String(format:"%.2f",Double(b.width)/1000*size)) }
  out[page]=L }
try! JSONSerialization.data(withJSONObject:out).write(to:URL(fileURLWithPath:CommandLine.arguments[2]))
