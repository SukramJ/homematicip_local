function e(e,t,i,s){var a,r=arguments.length,n=r<3?t:null===s?s=Object.getOwnPropertyDescriptor(t,i):s;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(e,t,i,s);else for(var o=e.length-1;o>=0;o--)(a=e[o])&&(n=(r<3?a(n):r>3?a(t,i,n):a(t,i))||n);return r>3&&n&&Object.defineProperty(t,i,n),n}"function"==typeof SuppressedError&&SuppressedError;const t=globalThis,i=t.ShadowRoot&&(void 0===t.ShadyCSS||t.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,s=Symbol(),a=new WeakMap;let r=class{constructor(e,t,i){if(this._$cssResult$=!0,i!==s)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o;const t=this.t;if(i&&void 0===e){const i=void 0!==t&&1===t.length;i&&(e=a.get(t)),void 0===e&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),i&&a.set(t,e))}return e}toString(){return this.cssText}};const n=(e,...t)=>{const i=1===e.length?e[0]:t.reduce((t,i,s)=>t+(e=>{if(!0===e._$cssResult$)return e.cssText;if("number"==typeof e)return e;throw Error("Value passed to 'css' function must be a 'css' function result: "+e+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+e[s+1],e[0]);return new r(i,e,s)},o=i?e=>e:e=>e instanceof CSSStyleSheet?(e=>{let t="";for(const i of e.cssRules)t+=i.cssText;return(e=>new r("string"==typeof e?e:e+"",void 0,s))(t)})(e):e,{is:l,defineProperty:d,getOwnPropertyDescriptor:c,getOwnPropertyNames:h,getOwnPropertySymbols:_,getPrototypeOf:p}=Object,u=globalThis,v=u.trustedTypes,m=v?v.emptyScript:"",g=u.reactiveElementPolyfillSupport,f=(e,t)=>e,b={toAttribute(e,t){switch(t){case Boolean:e=e?m:null;break;case Object:case Array:e=null==e?e:JSON.stringify(e)}return e},fromAttribute(e,t){let i=e;switch(t){case Boolean:i=null!==e;break;case Number:i=null===e?null:Number(e);break;case Object:case Array:try{i=JSON.parse(e)}catch(e){i=null}}return i}},y=(e,t)=>!l(e,t),x={attribute:!0,type:String,converter:b,reflect:!1,useDefault:!1,hasChanged:y};Symbol.metadata??=Symbol("metadata"),u.litPropertyMetadata??=new WeakMap;let k=class extends HTMLElement{static addInitializer(e){this._$Ei(),(this.l??=[]).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=x){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){const i=Symbol(),s=this.getPropertyDescriptor(e,i,t);void 0!==s&&d(this.prototype,e,s)}}static getPropertyDescriptor(e,t,i){const{get:s,set:a}=c(this.prototype,e)??{get(){return this[t]},set(e){this[t]=e}};return{get:s,set(t){const r=s?.call(this);a?.call(this,t),this.requestUpdate(e,r,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)??x}static _$Ei(){if(this.hasOwnProperty(f("elementProperties")))return;const e=p(this);e.finalize(),void 0!==e.l&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(f("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(f("properties"))){const e=this.properties,t=[...h(e),..._(e)];for(const i of t)this.createProperty(i,e[i])}const e=this[Symbol.metadata];if(null!==e){const t=litPropertyMetadata.get(e);if(void 0!==t)for(const[e,i]of t)this.elementProperties.set(e,i)}this._$Eh=new Map;for(const[e,t]of this.elementProperties){const i=this._$Eu(e,t);void 0!==i&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){const t=[];if(Array.isArray(e)){const i=new Set(e.flat(1/0).reverse());for(const e of i)t.unshift(o(e))}else void 0!==e&&t.push(o(e));return t}static _$Eu(e,t){const i=t.attribute;return!1===i?void 0:"string"==typeof i?i:"string"==typeof e?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(e=>this.enableUpdating=e),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(e=>e(this))}addController(e){(this._$EO??=new Set).add(e),void 0!==this.renderRoot&&this.isConnected&&e.hostConnected?.()}removeController(e){this._$EO?.delete(e)}_$E_(){const e=new Map,t=this.constructor.elementProperties;for(const i of t.keys())this.hasOwnProperty(i)&&(e.set(i,this[i]),delete this[i]);e.size>0&&(this._$Ep=e)}createRenderRoot(){const e=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return((e,s)=>{if(i)e.adoptedStyleSheets=s.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(const i of s){const s=document.createElement("style"),a=t.litNonce;void 0!==a&&s.setAttribute("nonce",a),s.textContent=i.cssText,e.appendChild(s)}})(e,this.constructor.elementStyles),e}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(e=>e.hostConnected?.())}enableUpdating(e){}disconnectedCallback(){this._$EO?.forEach(e=>e.hostDisconnected?.())}attributeChangedCallback(e,t,i){this._$AK(e,i)}_$ET(e,t){const i=this.constructor.elementProperties.get(e),s=this.constructor._$Eu(e,i);if(void 0!==s&&!0===i.reflect){const a=(void 0!==i.converter?.toAttribute?i.converter:b).toAttribute(t,i.type);this._$Em=e,null==a?this.removeAttribute(s):this.setAttribute(s,a),this._$Em=null}}_$AK(e,t){const i=this.constructor,s=i._$Eh.get(e);if(void 0!==s&&this._$Em!==s){const e=i.getPropertyOptions(s),a="function"==typeof e.converter?{fromAttribute:e.converter}:void 0!==e.converter?.fromAttribute?e.converter:b;this._$Em=s;const r=a.fromAttribute(t,e.type);this[s]=r??this._$Ej?.get(s)??r,this._$Em=null}}requestUpdate(e,t,i,s=!1,a){if(void 0!==e){const r=this.constructor;if(!1===s&&(a=this[e]),i??=r.getPropertyOptions(e),!((i.hasChanged??y)(a,t)||i.useDefault&&i.reflect&&a===this._$Ej?.get(e)&&!this.hasAttribute(r._$Eu(e,i))))return;this.C(e,t,i)}!1===this.isUpdatePending&&(this._$ES=this._$EP())}C(e,t,{useDefault:i,reflect:s,wrapped:a},r){i&&!(this._$Ej??=new Map).has(e)&&(this._$Ej.set(e,r??t??this[e]),!0!==a||void 0!==r)||(this._$AL.has(e)||(this.hasUpdated||i||(t=void 0),this._$AL.set(e,t)),!0===s&&this._$Em!==e&&(this._$Eq??=new Set).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}const e=this.scheduleUpdate();return null!=e&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(const[e,t]of this._$Ep)this[e]=t;this._$Ep=void 0}const e=this.constructor.elementProperties;if(e.size>0)for(const[t,i]of e){const{wrapped:e}=i,s=this[t];!0!==e||this._$AL.has(t)||void 0===s||this.C(t,void 0,i,s)}}let e=!1;const t=this._$AL;try{e=this.shouldUpdate(t),e?(this.willUpdate(t),this._$EO?.forEach(e=>e.hostUpdate?.()),this.update(t)):this._$EM()}catch(t){throw e=!1,this._$EM(),t}e&&this._$AE(t)}willUpdate(e){}_$AE(e){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(e){}firstUpdated(e){}};k.elementStyles=[],k.shadowRootOptions={mode:"open"},k[f("elementProperties")]=new Map,k[f("finalized")]=new Map,g?.({ReactiveElement:k}),(u.reactiveElementVersions??=[]).push("2.1.2");const $=globalThis,w=e=>e,S=$.trustedTypes,C=S?S.createPolicy("lit-html",{createHTML:e=>e}):void 0,E="$lit$",A=`lit$${Math.random().toFixed(9).slice(2)}$`,D="?"+A,I=`<${D}>`,T=document,M=()=>T.createComment(""),P=e=>null===e||"object"!=typeof e&&"function"!=typeof e,L=Array.isArray,z="[ \t\n\f\r]",N=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,R=/-->/g,U=/>/g,W=RegExp(`>|${z}(?:([^\\s"'>=/]+)(${z}*=${z}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,"g"),B=/'/g,F=/"/g,V=/^(?:script|style|textarea|title)$/i,O=(e,...t)=>({_$litType$:1,strings:e,values:t}),H=Symbol.for("lit-noChange"),j=Symbol.for("lit-nothing"),K=new WeakMap,G=T.createTreeWalker(T,129);function Y(e,t){if(!L(e)||!e.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==C?C.createHTML(t):t}class Z{constructor({strings:e,_$litType$:t},i){let s;this.parts=[];let a=0,r=0;const n=e.length-1,o=this.parts,[l,d]=((e,t)=>{const i=e.length-1,s=[];let a,r=2===t?"<svg>":3===t?"<math>":"",n=N;for(let t=0;t<i;t++){const i=e[t];let o,l,d=-1,c=0;for(;c<i.length&&(n.lastIndex=c,l=n.exec(i),null!==l);)c=n.lastIndex,n===N?"!--"===l[1]?n=R:void 0!==l[1]?n=U:void 0!==l[2]?(V.test(l[2])&&(a=RegExp("</"+l[2],"g")),n=W):void 0!==l[3]&&(n=W):n===W?">"===l[0]?(n=a??N,d=-1):void 0===l[1]?d=-2:(d=n.lastIndex-l[2].length,o=l[1],n=void 0===l[3]?W:'"'===l[3]?F:B):n===F||n===B?n=W:n===R||n===U?n=N:(n=W,a=void 0);const h=n===W&&e[t+1].startsWith("/>")?" ":"";r+=n===N?i+I:d>=0?(s.push(o),i.slice(0,d)+E+i.slice(d)+A+h):i+A+(-2===d?t:h)}return[Y(e,r+(e[i]||"<?>")+(2===t?"</svg>":3===t?"</math>":"")),s]})(e,t);if(this.el=Z.createElement(l,i),G.currentNode=this.el.content,2===t||3===t){const e=this.el.content.firstChild;e.replaceWith(...e.childNodes)}for(;null!==(s=G.nextNode())&&o.length<n;){if(1===s.nodeType){if(s.hasAttributes())for(const e of s.getAttributeNames())if(e.endsWith(E)){const t=d[r++],i=s.getAttribute(e).split(A),n=/([.?@])?(.*)/.exec(t);o.push({type:1,index:a,name:n[2],strings:i,ctor:"."===n[1]?ee:"?"===n[1]?te:"@"===n[1]?ie:J}),s.removeAttribute(e)}else e.startsWith(A)&&(o.push({type:6,index:a}),s.removeAttribute(e));if(V.test(s.tagName)){const e=s.textContent.split(A),t=e.length-1;if(t>0){s.textContent=S?S.emptyScript:"";for(let i=0;i<t;i++)s.append(e[i],M()),G.nextNode(),o.push({type:2,index:++a});s.append(e[t],M())}}}else if(8===s.nodeType)if(s.data===D)o.push({type:2,index:a});else{let e=-1;for(;-1!==(e=s.data.indexOf(A,e+1));)o.push({type:7,index:a}),e+=A.length-1}a++}}static createElement(e,t){const i=T.createElement("template");return i.innerHTML=e,i}}function q(e,t,i=e,s){if(t===H)return t;let a=void 0!==s?i._$Co?.[s]:i._$Cl;const r=P(t)?void 0:t._$litDirective$;return a?.constructor!==r&&(a?._$AO?.(!1),void 0===r?a=void 0:(a=new r(e),a._$AT(e,i,s)),void 0!==s?(i._$Co??=[])[s]=a:i._$Cl=a),void 0!==a&&(t=q(e,a._$AS(e,t.values),a,s)),t}class Q{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){const{el:{content:t},parts:i}=this._$AD,s=(e?.creationScope??T).importNode(t,!0);G.currentNode=s;let a=G.nextNode(),r=0,n=0,o=i[0];for(;void 0!==o;){if(r===o.index){let t;2===o.type?t=new X(a,a.nextSibling,this,e):1===o.type?t=new o.ctor(a,o.name,o.strings,this,e):6===o.type&&(t=new se(a,this,e)),this._$AV.push(t),o=i[++n]}r!==o?.index&&(a=G.nextNode(),r++)}return G.currentNode=T,s}p(e){let t=0;for(const i of this._$AV)void 0!==i&&(void 0!==i.strings?(i._$AI(e,i,t),t+=i.strings.length-2):i._$AI(e[t])),t++}}class X{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(e,t,i,s){this.type=2,this._$AH=j,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=i,this.options=s,this._$Cv=s?.isConnected??!0}get parentNode(){let e=this._$AA.parentNode;const t=this._$AM;return void 0!==t&&11===e?.nodeType&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=q(this,e,t),P(e)?e===j||null==e||""===e?(this._$AH!==j&&this._$AR(),this._$AH=j):e!==this._$AH&&e!==H&&this._(e):void 0!==e._$litType$?this.$(e):void 0!==e.nodeType?this.T(e):(e=>L(e)||"function"==typeof e?.[Symbol.iterator])(e)?this.k(e):this._(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==j&&P(this._$AH)?this._$AA.nextSibling.data=e:this.T(T.createTextNode(e)),this._$AH=e}$(e){const{values:t,_$litType$:i}=e,s="number"==typeof i?this._$AC(e):(void 0===i.el&&(i.el=Z.createElement(Y(i.h,i.h[0]),this.options)),i);if(this._$AH?._$AD===s)this._$AH.p(t);else{const e=new Q(s,this),i=e.u(this.options);e.p(t),this.T(i),this._$AH=e}}_$AC(e){let t=K.get(e.strings);return void 0===t&&K.set(e.strings,t=new Z(e)),t}k(e){L(this._$AH)||(this._$AH=[],this._$AR());const t=this._$AH;let i,s=0;for(const a of e)s===t.length?t.push(i=new X(this.O(M()),this.O(M()),this,this.options)):i=t[s],i._$AI(a),s++;s<t.length&&(this._$AR(i&&i._$AB.nextSibling,s),t.length=s)}_$AR(e=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);e!==this._$AB;){const t=w(e).nextSibling;w(e).remove(),e=t}}setConnected(e){void 0===this._$AM&&(this._$Cv=e,this._$AP?.(e))}}class J{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,i,s,a){this.type=1,this._$AH=j,this._$AN=void 0,this.element=e,this.name=t,this._$AM=s,this.options=a,i.length>2||""!==i[0]||""!==i[1]?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=j}_$AI(e,t=this,i,s){const a=this.strings;let r=!1;if(void 0===a)e=q(this,e,t,0),r=!P(e)||e!==this._$AH&&e!==H,r&&(this._$AH=e);else{const s=e;let n,o;for(e=a[0],n=0;n<a.length-1;n++)o=q(this,s[i+n],t,n),o===H&&(o=this._$AH[n]),r||=!P(o)||o!==this._$AH[n],o===j?e=j:e!==j&&(e+=(o??"")+a[n+1]),this._$AH[n]=o}r&&!s&&this.j(e)}j(e){e===j?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e??"")}}class ee extends J{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===j?void 0:e}}class te extends J{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==j)}}class ie extends J{constructor(e,t,i,s,a){super(e,t,i,s,a),this.type=5}_$AI(e,t=this){if((e=q(this,e,t,0)??j)===H)return;const i=this._$AH,s=e===j&&i!==j||e.capture!==i.capture||e.once!==i.once||e.passive!==i.passive,a=e!==j&&(i===j||s);s&&this.element.removeEventListener(this.name,this,i),a&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){"function"==typeof this._$AH?this._$AH.call(this.options?.host??this.element,e):this._$AH.handleEvent(e)}}class se{constructor(e,t,i){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(e){q(this,e)}}const ae={I:X},re=$.litHtmlPolyfillSupport;re?.(Z,X),($.litHtmlVersions??=[]).push("3.3.3");const ne=globalThis;let oe=class extends k{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){const e=super.createRenderRoot();return this.renderOptions.renderBefore??=e.firstChild,e}update(e){const t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=((e,t,i)=>{const s=i?.renderBefore??t;let a=s._$litPart$;if(void 0===a){const e=i?.renderBefore??null;s._$litPart$=a=new X(t.insertBefore(M(),e),e,void 0,i??{})}return a._$AI(e),a})(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return H}};oe._$litElement$=!0,oe.finalized=!0,ne.litElementHydrateSupport?.({LitElement:oe});const le=ne.litElementPolyfillSupport;le?.({LitElement:oe}),(ne.litElementVersions??=[]).push("4.2.2");const de={attribute:!0,type:String,converter:b,reflect:!1,hasChanged:y},ce=(e=de,t,i)=>{const{kind:s,metadata:a}=i;let r=globalThis.litPropertyMetadata.get(a);if(void 0===r&&globalThis.litPropertyMetadata.set(a,r=new Map),"setter"===s&&((e=Object.create(e)).wrapped=!0),r.set(i.name,e),"accessor"===s){const{name:s}=i;return{set(i){const a=t.get.call(this);t.set.call(this,i),this.requestUpdate(s,a,e,!0,i)},init(t){return void 0!==t&&this.C(s,void 0,e,t),t}}}if("setter"===s){const{name:s}=i;return function(i){const a=this[s];t.call(this,i),this.requestUpdate(s,a,e,!0,i)}}throw Error("Unsupported decorator location: "+s)};function he(e){return(t,i)=>"object"==typeof i?ce(e,t,i):((e,t,i)=>{const s=t.hasOwnProperty(i);return t.constructor.createProperty(i,e),s?Object.getOwnPropertyDescriptor(t,i):void 0})(e,t,i)}function _e(e){return he({...e,state:!0,attribute:!1})}const pe=e=>(...t)=>({_$litDirective$:e,values:t});let ue=class{constructor(e){}get _$AU(){return this._$AM._$AU}_$AT(e,t,i){this._$Ct=e,this._$AM=t,this._$Ci=i}_$AS(e,t){return this.update(e,t)}update(e,t){return this.render(...t)}};const{I:ve}=ae,me=e=>e,ge=()=>document.createComment(""),fe=(e,t,i)=>{const s=e._$AA.parentNode,a=void 0===t?e._$AB:t._$AA;if(void 0===i){const t=s.insertBefore(ge(),a),r=s.insertBefore(ge(),a);i=new ve(t,r,e,e.options)}else{const t=i._$AB.nextSibling,r=i._$AM,n=r!==e;if(n){let t;i._$AQ?.(e),i._$AM=e,void 0!==i._$AP&&(t=e._$AU)!==r._$AU&&i._$AP(t)}if(t!==a||n){let e=i._$AA;for(;e!==t;){const t=me(e).nextSibling;me(s).insertBefore(e,a),e=t}}}return i},be=(e,t,i=e)=>(e._$AI(t,i),e),ye={},xe=(e,t=ye)=>e._$AH=t,ke=e=>{e._$AR(),e._$AA.remove()},$e=pe(class extends ue{constructor(){super(...arguments),this.key=j}render(e,t){return this.key=e,t}update(e,[t,i]){return t!==this.key&&(xe(e),this.key=t),i}});function we(e){return t=>(customElements.get(e)||customElements.define(e,t),t)}const Se=n`
  :host {
    display: block;
    font-family: var(--paper-font-body1_-_font-family, "Roboto", sans-serif);
    color: var(--primary-text-color);
  }

  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px;
    font-size: 18px;
    font-weight: 500;
  }

  .card-content {
    padding: 0 16px 16px;
  }

  .device-info {
    color: var(--secondary-text-color);
    font-size: 14px;
    margin-top: 4px;
  }

  .back-button {
    --ha-icon-button-size: 48px;
    --ha-icon-button-icon-size: 24px;
    color: var(--primary-color);
    margin-left: -12px;
    margin-bottom: 4px;
  }

  .loading {
    display: flex;
    justify-content: center;
    padding: 32px;
  }

  .empty-state {
    text-align: center;
    padding: 32px;
    color: var(--secondary-text-color);
  }

  .error {
    color: var(--error-color, #db4437);
    padding: 16px;
  }

  .action-bar {
    display: flex;
    justify-content: flex-end;
    gap: 8px;
    padding: 16px;
    border-top: 1px solid var(--divider-color);
  }

  .modified-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background-color: var(--primary-color);
    margin-left: 8px;
  }

  .section-header {
    font-size: 16px;
    font-weight: 500;
    padding: 16px 0 8px;
    border-bottom: 1px solid var(--divider-color);
    margin-bottom: 8px;
  }

  .parameter-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 0;
    min-height: 48px;
  }

  .parameter-label {
    font-size: 14px;
    flex: 1;
    min-width: 0;
  }

  .parameter-unit {
    color: var(--secondary-text-color);
    font-size: 12px;
    margin-left: 4px;
  }

  .parameter-control {
    flex: 0 0 auto;
    max-width: 280px;
  }

  .validation-error {
    color: var(--error-color, #db4437);
    font-size: 12px;
    margin-top: 4px;
  }

  .status-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
    gap: 8px;
    padding: 8px 0;
  }

  .status-item {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 14px;
  }

  .status-icon {
    width: 20px;
    text-align: center;
  }

  .truncate {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 11px;
    font-weight: 500;
    padding: 2px 8px;
    border-radius: 12px;
    white-space: nowrap;
  }
  .badge.success {
    background: rgba(var(--rgb-green, 76, 175, 80), 0.15);
    color: var(--success-color, #4caf50);
  }
  .badge.warning {
    background: rgba(var(--rgb-amber, 255, 152, 0), 0.15);
    color: var(--warning-color, #ff9800);
  }
  .badge.error {
    background: rgba(var(--rgb-red, 244, 67, 54), 0.15);
    color: var(--error-color, #db4437);
  }
  .badge.info {
    background: rgba(var(--rgb-blue, 33, 150, 243), 0.15);
    color: var(--info-color, #2196f3);
  }

  /* ---- Responsive: mobile (< 600px) ---- */
  @media (max-width: 600px) {
    .parameter-row {
      flex-direction: column;
      align-items: flex-start;
      gap: 8px;
    }

    .parameter-control {
      max-width: 100%;
      width: 100%;
    }

    .action-bar {
      flex-direction: column;
      gap: 8px;
    }

    .action-bar ha-button {
      width: 100%;
    }

    .status-grid {
      grid-template-columns: 1fr;
    }

    .action-bar-sticky {
      position: sticky;
      bottom: 0;
      background: var(--card-background-color, #fff);
      z-index: 1;
      box-shadow: 0 -2px 8px rgba(0, 0, 0, 0.1);
    }
  }
`,Ce="openccu-loom";function Ee(e){if("object"==typeof e&&null!==e){const{message:t,code:i}=e;if("string"==typeof t&&t)return t;if("string"==typeof i&&i)return i;if(!(e instanceof Error))try{return JSON.stringify(e)??String(e)}catch{return String(e)}}return String(e)}const Ae=new Set(["BidCos-RF","BidCos-Wired","HmIP-RF"]);function De(e,t){return`/api/homematicip_local/${encodeURIComponent(e)}/device_icon/${encodeURIComponent(t)}`}async function Ie(e,t){return(await e.callWS({type:"homematicip_local/config/list_devices",entry_id:t})).devices}async function Te(e,t,i,s,a="",r="MASTER"){return e.callWS({type:"homematicip_local/config/get_form_schema",entry_id:t,interface_id:i,channel_address:s,channel_type:a,paramset_key:r})}async function Me(e,t,i,s,a="MASTER"){return e.callWS({type:"homematicip_local/config/session_open",entry_id:t,interface_id:i,channel_address:s,paramset_key:a})}async function Pe(e,t,i,s,a,r="MASTER"){return e.callWS({type:"homematicip_local/config/session_set",entry_id:t,channel_address:i,parameter:s,value:a,paramset_key:r})}async function Le(e,t,i,s,a){return e.callWS({type:"homematicip_local/config/get_link_form_schema",entry_id:t,interface_id:i,sender_channel_address:s,receiver_channel_address:a})}async function ze(e,t,i,s,a,r){return e.callWS({type:"homematicip_local/config/put_link_paramset",entry_id:t,interface_id:i,sender_channel_address:s,receiver_channel_address:a,values:r})}async function Ne(e,t,i,s,a){try{return await e.callWS({type:"homematicip_local/config/get_link_profiles",entry_id:t,interface_id:i,sender_channel_address:s,receiver_channel_address:a})}catch{return null}}async function Re(e,t){return(await e.callWS({type:"homematicip_local/config/list_schedule_devices",entry_id:t})).devices}async function Ue(e,t,i,s){return e.callWS({type:"homematicip_local/config/get_climate_schedule",entry_id:t,device_address:i,...s&&{profile:s}})}async function We(e,t,i,s,a,r,n){return e.callWS({type:"homematicip_local/config/set_climate_schedule_weekday",entry_id:t,device_address:i,profile:s,weekday:a,base_temperature:r,simple_weekday_list:n})}async function Be(e,t,i,s){return e.callWS({type:"homematicip_local/config/set_device_schedule",entry_id:t,device_address:i,schedule_data:s})}async function Fe(e,t){return e.callWS({type:"homematicip_local/config/get_user_permissions",entry_id:t})}const Ve={op:"replay_lost"};async function Oe(e,t){return e.callWS({type:"homematicip_local/loom/editor/manifest",entry_id:t})}async function He(e,t){return e.callWS({type:"homematicip_local/integration/get_system_health",entry_id:t})}async function je(e,t){return(await e.callWS({type:"homematicip_local/integration/get_command_throttle_stats",entry_id:t})).throttle_stats}async function Ke(e,t,i=50,s){return e.callWS({type:"homematicip_local/integration/get_incidents",entry_id:t,limit:i,...s})}async function Ge(e,t){return e.callWS({type:"homematicip_local/integration/get_feature_overview",entry_id:t})}async function Ye(e,t){return e.callWS({type:"homematicip_local/ccu/get_system_information",entry_id:t})}async function Ze(e,t){return e.callWS({type:"homematicip_local/ccu/get_install_mode_status",entry_id:t})}async function qe(e,t){return(await e.callWS({type:"homematicip_local/ccu/get_signal_quality",entry_id:t})).devices}async function Qe(e,t){return e.callWS({type:"homematicip_local/ccu/get_firmware_overview",entry_id:t})}async function Xe(e,t){return(await e.callWS({type:"homematicip_local/ccu/get_inbox_devices",entry_id:t})).devices}async function Je(e,t){return(await e.callWS({type:"homematicip_local/ccu/get_service_messages",entry_id:t})).messages}async function et(e,t){return(await e.callWS({type:"homematicip_local/ccu/get_alarm_messages",entry_id:t})).alarms}const tt=["MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY","SUNDAY"],it=["fixed_time","astro","fixed_if_before_astro","astro_if_before_fixed","fixed_if_after_astro","astro_if_after_fixed","earliest","latest"],st=["lock_autorelock_end","lock_autorelock_start","unlock_autorelock_end","autorelock_end"];function at(e,t){return!t||0===t.length||t.includes(e)}const rt={switch:{levelType:"binary",hasLevel2:!1,hasDuration:!0,hasRampTime:!1},light:{levelType:"percentage",hasLevel2:!1,hasDuration:!0,hasRampTime:!0},cover:{levelType:"percentage",hasLevel2:!0,hasDuration:!1,hasRampTime:!1},valve:{levelType:"binary",hasLevel2:!1,hasDuration:!0,hasRampTime:!1},lock:{levelType:"binary",hasLevel2:!1,hasDuration:!1,hasRampTime:!1}},nt=["ms","s","min","h"];function ot(e){const[t,i]=e.split(":").map(Number);return 60*t+i}function lt(e){const t=e%60;return`${Math.floor(e/60).toString().padStart(2,"0")}:${t.toString().padStart(2,"0")}`}function dt(e,t="24"){if("24"===t)return e;const[i,s]=e.split(":");let a=parseInt(i,10);if(24===a)return"12:00 AM";const r=a>=12?"PM":"AM";return 0===a?a=12:a>12&&(a-=12),`${a}:${s||"00"} ${r}`}function ct(e){return e<10?"#2b9af9":e<14?"#40c4ff":e<17?"#26c6da":e<19?"#66bb6a":e<21?"#9ccc65":e<23?"#ffb74d":e<25?"#ff8100":"#f4511e"}class ht{constructor(e=50){this._stack=[],this._index=-1,this._maxSize=e}push(e){this._stack=this._stack.slice(0,this._index+1),this._stack.push(e),this._stack.length>this._maxSize&&this._stack.shift(),this._index=this._stack.length-1}undo(){if(this.canUndo)return this._index--,this._stack[this._index]}redo(){if(this.canRedo)return this._index++,this._stack[this._index]}get canUndo(){return this._index>0}get canRedo(){return this._index<this._stack.length-1}get current(){if(!(this._index<0||this._index>=this._stack.length))return this._stack[this._index]}clear(){this._stack=[],this._index=-1}}function _t(e){const{base_temperature:t,periods:i}=e,s=[],a=[...i].sort((e,t)=>ot(e.starttime)-ot(t.starttime));for(let e=0;e<a.length;e++){const t=a[e];s.push({startTime:t.starttime,startMinutes:ot(t.starttime),endTime:t.endtime,endMinutes:ot(t.endtime),temperature:t.temperature,slot:e+1})}const r=vt(s,t),n=Math.min(...r.map(e=>e.temperature));return{blocks:r.filter(e=>e.temperature!==n).map((e,t)=>({...e,slot:t+1})),baseTemperature:n}}function pt(e,t){const i=[],s=[...e].sort((e,t)=>e.startMinutes-t.startMinutes);for(const e of s)i.push({starttime:e.startTime,endtime:e.endTime,temperature:e.temperature});return{base_temperature:t,periods:i}}function ut(e){if(0===e.length)return[];const t=[...e].sort((e,t)=>e.startMinutes-t.startMinutes),i=[];let s={...t[0]};for(let e=1;e<t.length;e++){const a=t[e];s.endMinutes===a.startMinutes&&s.temperature===a.temperature?s={...s,endTime:a.endTime,endMinutes:a.endMinutes}:(i.push(s),s={...a})}return i.push(s),i.map((e,t)=>({...e,slot:t+1}))}function vt(e,t){if(0===e.length)return[{startTime:"00:00",startMinutes:0,endTime:"24:00",endMinutes:1440,temperature:t,slot:1}];const i=[...e].sort((e,t)=>e.startMinutes-t.startMinutes),s=[];let a=0;for(const e of i)e.startMinutes>a&&s.push({startTime:lt(a),startMinutes:a,endTime:e.startTime,endMinutes:e.startMinutes,temperature:t,slot:s.length+1}),s.push({...e,slot:s.length+1}),a=e.endMinutes;return a<1440&&s.push({startTime:lt(a),startMinutes:a,endTime:"24:00",endMinutes:1440,temperature:t,slot:s.length+1}),ut(s)}function mt(e){return[...e].sort((e,t)=>e.startMinutes-t.startMinutes).map((e,t)=>({...e,slot:t+1}))}function gt(e){return Boolean(Array.isArray(e.weekdays)&&e.weekdays.length>0&&Array.isArray(e.target_channels)&&e.target_channels.length>0)}function ft(e){return"fixed_time"!==e}const bt=/^(\d+(?:\.\d+)?)\s*(ms|s|min|h)$/,yt="permanent";function xt(e){return"string"==typeof e&&e.trim().toLowerCase()===yt}const kt={ms:3100,s:31,min:31,h:30};function $t(e){return{max:kt[e],step:"ms"===e?100:1}}function wt(e){const t=e.trim().match(bt);return t?{value:parseFloat(t[1]),unit:t[2]}:null}function St(e,t){return`${e}${t}`}function Ct(e){const t=wt(e);return!!t&&!(t.value<0)&&t.value<=kt[t.unit]}function Et(e){const t={weekdays:e.weekdays,time:e.time,target_channels:e.target_channels,level:e.level};return"fixed_time"!==e.condition&&(t.condition=e.condition),null!==e.astro_type&&(t.astro_type=e.astro_type),0!==e.astro_offset_minutes&&(t.astro_offset_minutes=e.astro_offset_minutes),null!==e.level_2&&(t.level_2=e.level_2),null!==e.duration&&(t.duration=e.duration),null!==e.ramp_time&&(t.ramp_time=e.ramp_time),null!==e.lock_mode&&(t.lock_mode=e.lock_mode),null!==e.lock_action&&(t.lock_action=e.lock_action),null!==e.permission&&(t.permission=e.permission),t}function At(e){const t={};for(const[i,s]of Object.entries(e))t[i]=Et(s);return t}function Dt(e,t=5,i=30.5){const{base_temperature:s,periods:a}=e;if(s<t||s>i)return{key:"temperatureOutOfRange",params:{block:"base",min:`${t}`,max:`${i}`}};let r=0;for(let e=0;e<a.length;e++){const s=a[e];if(!s.starttime||!s.endtime||void 0===s.temperature)return{key:"slotMissingValues",params:{slot:`${e+1}`}};const n=ot(s.starttime),o=ot(s.endtime);if(o<=n)return{key:"blockEndBeforeStart",params:{block:`${e+1}`}};if(n<r)return{key:"slotTimeBackwards",params:{slot:`${e+1}`,time:s.starttime}};if(s.temperature<t||s.temperature>i)return{key:"temperatureOutOfRange",params:{block:`${e+1}`,min:`${t}`,max:`${i}`}};r=o}return null}function It(e){const{base_temperature:t,periods:i}=e;return Number.isFinite(t)&&Array.isArray(i)&&i.every(e=>{if("object"!=typeof e||null===e)return!1;const{starttime:t,endtime:i,temperature:s}=e;return["string","undefined"].includes(typeof t)&&["string","undefined"].includes(typeof i)&&(void 0===s||Number.isFinite(s))})}class Tt extends Error{constructor(){super("The file is larger than 1048576 bytes"),this.name="ImportFileTooLargeError"}}async function Mt(e){if(e.size>1048576)throw new Tt;return e.text()}const Pt=e=>"object"==typeof e&&null!==e&&!Array.isArray(e),Lt=(e,t)=>Object.hasOwn(e,String(t))?e[String(t)]:String(t),zt=e=>Array.isArray(e)?e:[],Nt={en:{common:{back:"Back",loading:"Loading...",save:"Save",cancel:"Cancel",yes:"Yes",no:"No",retry:"Retry",close:"Close",file_too_large:"The file is too large for an import.",error_loading:"Failed to load."},device_list:{title:"Homematic Device Configuration",select_ccu:"CCU",select_placeholder:"Select a CCU...",search_placeholder:"Search devices...",no_entry_selected:"Please select a CCU to view devices.",no_entry_hint:"Select a CCU above to view its devices.",no_devices:"No configurable devices found.",channels:"channels",unreachable:"Unreachable",reachable:"Reachable",low_battery:"Low battery",config_pending:"Configuration pending",sort_by:"Sort by",sort_name:"Name",sort_address:"Address",sort_model:"Model"},device_detail:{address:"Address",firmware:"Firmware",channel:"Channel",configure_master:"Configure MASTER",no_master_config:"No MASTER configuration available.",not_found:"Device not found.",yes:"Yes",no:"No",reachable:"Reachable",unreachable:"Unreachable",export:"Export",import:"Import",export_success:"Configuration exported successfully.",export_failed:"Failed to export configuration.",import_confirm_title:"Import Configuration",import_confirm_text:"Write these {count} value(s) of the file to channel {channel}?",import_success:"Configuration imported successfully.",import_failed:"Failed to import configuration.",import_validation_failed:"Import validation failed.",show_history:"Change History",show_links:"Direct Links",show_schedules:"Schedules",rssi_device:"RSSI Device",rssi_peer:"RSSI Peer",dutycycle:"DC Limit",low_bat:"Low Battery",unreach:"Reachability",config_pending_label:"Config Pending",device_config:"Device Configuration",virtual:"Virtual",copy:"Copy",copied:"Copied to clipboard.",copy_failed:"Failed to copy.",schedule_channel_hint:"Managed via schedules",edit_schedule:"Edit Schedule"},form_parameter:{toggle_on:"On",toggle_off:"Off",custom_value:"Custom value",auto_detect:"Auto-detect",detecting:"Detecting...",detect_failed:"Detection failed"},time_selector:{base:"Base",factor:"Factor",unit:"Time unit",value:"Value",unit_inactive:"Not active",unit_100ms:"100 milliseconds",unit_seconds:"Seconds",unit_5seconds:"5-second steps",unit_10seconds:"10-second steps",unit_minutes:"Minutes",unit_5minutes:"5-minute steps",unit_10minutes:"10-minute steps",unit_hours:"Hours",permanent:"Permanent"},channel_config:{save:"Save",saving:"Saving...",discard:"Discard Changes",reset_defaults:"Reset to Defaults",confirm_save_title:"Save Changes",confirm_save_text:"Apply {count} change(s) to the device?",unsaved_title:"Unsaved Changes",unsaved_warning:"You have unsaved changes. Discard them and go back?",save_success:"Changes saved successfully.",save_failed:"Failed to save changes.",validation_failed:"Validation failed. Please check the highlighted fields.",undo:"Undo",redo:"Redo",expert_mode:"Expert mode",expert_mode_hint:"Show advanced parameters"},change_history:{title:"Change History",empty:"No configuration changes recorded.",source_manual_hint:"Changed manually via the configuration UI",source_import_hint:"Applied via a configuration import",source_copy_hint:"Copied from another channel",clear:"Clear History",clear_confirm_title:"Clear History",clear_confirm_text:"Delete all history entries? This cannot be undone.",clear_success:"History cleared ({count} entries removed).",clear_failed:"Failed to clear history.",source_manual:"Manual",source_import:"Import",source_copy:"Copy",parameters_changed:"{count} parameter(s) changed"},device_links:{title:"Direct Links",subtitle:"Direct links for {device}",empty:"No direct links configured.",empty_hint:"Create a new link to connect devices directly.",add_link:"New Link",outgoing:"Outgoing",incoming:"Incoming",configure:"Configure",delete:"Delete",delete_confirm_title:"Delete Link",delete_confirm_text:"Remove the direct link from {sender} to {receiver}? The devices will no longer communicate directly.",delete_success:"Link deleted successfully.",delete_failed:"Failed to delete link.",channel_group:"Channel {channel}",sort_by:"Sort by",sort_channel:"Channel",sort_sender:"Sender",sort_receiver:"Receiver"},link_config:{title:"Link Configuration",sender:"Sender",receiver:"Receiver",save_success:"Link configuration saved.",save_failed:"Failed to save link configuration.",discard:"Discard Changes",confirm_save_title:"Save Link Changes",confirm_save_text:"Apply {count} change(s) to this link?",unsaved_title:"Unsaved Changes",unsaved_warning:"You have unsaved changes. Discard them and go back?",receiver_params:"Receiver Parameters",sender_params:"Sender Parameters",no_params:"No configurable parameters for this link.",profile:"Profile",short_keypress:"Short keypress",long_keypress:"Long keypress",last_value:"Last value",custom_time:"Custom",test_profile:"Test profile",test_profile_confirm:'Write the values of the profile "{profile}" to the link {sender} → {receiver}? They stay on the device until other values are written.',test_profile_success:"Profile applied successfully",test_profile_failed:"Failed to apply profile"},device_schedule:{title:"Schedules",subtitle:"Schedules for {device}",select_device:"Select a device...",no_devices:"No devices with schedule support found.",schedule_type_climate:"Climate",schedule_type_default:"Device",profile:"Profile",active_profile:"Active profile",weekdays:"Mon,Tue,Wed,Thu,Fri,Sat,Sun",weekday_monday:"Monday",weekday_tuesday:"Tuesday",weekday_wednesday:"Wednesday",weekday_thursday:"Thursday",weekday_friday:"Friday",weekday_saturday:"Saturday",weekday_sunday:"Sunday",base_temperature:"Base temperature",temperature:"Temperature",time:"Time",from:"From",to:"To",add_period:"Add period",delete_period:"Delete",save:"Save",saving:"Saving...",save_success:"Schedule saved successfully.",save_failed:"Failed to save schedule.",load_failed:"Failed to load schedule.",reload:"Reload from device",reload_success:"Device configuration reloaded.",reload_failed:"Failed to reload device configuration.",export:"Export",import:"Import",import_confirm_title:"Import Schedule",import_confirm_text:"Replace the whole schedule of {device} with the {count} entries of this file?",import_confirm_climate:"Replace the schedule of {device}, profile {profile}, with the week of this file?",import_lock_entries:"These entries act on the lock or on user permissions:",import_success:"Schedule imported.",import_failed:"Failed to import schedule.",no_schedule_data:"No schedule data available.",click_to_edit:"Click on a time slot to edit the schedule",copy_schedule:"Copy schedule",paste_schedule:"Paste schedule",edit:"Edit {weekday}",add_time_block:"+ Add Time Block",edit_slot:"Edit",save_all:"Save all",discard:"Discard",keep_editing:"Keep editing",unsaved_changes:"Unsaved changes",confirm_discard_changes:"You have unsaved changes. Do you want to discard them?",save_slot:"Apply",cancel_slot_edit:"Cancel",remove_slot:"Remove",undo_shortcut:"Undo (Ctrl+Z)",redo_shortcut:"Redo (Ctrl+Y)",warnings_title:"Validation Warnings",base_temperature_description:"Temperature for unscheduled periods",temperature_periods:"Temperature Periods",invalid_schedule:"Invalid schedule: {error}",validation_block_end_before_start:"Block {block}: End time is before start time",validation_block_zero_duration:"Block {block}: Block has zero duration",validation_invalid_start_time:"Block {block}: Invalid start time",validation_invalid_end_time:"Block {block}: Invalid end time",validation_temp_out_of_range:"Block {block}: Temperature out of range ({min}-{max}°C)",validation_invalid_slot_count:"Invalid number of slots: {count} (expected 13)",validation_invalid_slot_key:"Invalid slot key: {key} (must be integer 1-13)",validation_missing_slot:"Missing slot {slot}",validation_slot_missing_values:"Slot {slot} missing ENDTIME or TEMPERATURE",validation_slot_time_backwards:"Slot {slot} time goes backwards: {time}",validation_slot_time_exceeds_day:"Slot {slot} time exceeds 24:00: {time}",validation_last_slot_must_end:"Last slot must end at 24:00",validation_schedule_must_be_object:"Schedule data must be an object",validation_missing_weekday:"Missing weekday: {weekday}",validation_invalid_weekday_data:"Invalid data for {weekday}",validation_weekday_error:"{weekday}: {details}",entries:"{count} entries",max_entries:"Max entries: {max}",level:"Level",duration:"Duration",condition:"Condition",target_channel:"Target channel",add_event:"Add Event",edit_event:"Edit Event",delete_event:"Delete Event",confirm_delete:"Are you sure you want to delete this event?",invalid_time:"Invalid time. Enter it as HH:MM, e.g. 07:30.",weekdays_label:"Weekdays",level_on:"On",level_off:"Off",permanent_on:"Permanent",show_more:"Show more",show_less:"Show less",slat:"Slat Position",ramp_time:"Ramp Time",astro_sunrise:"Sunrise",astro_sunset:"Sunset",astro_offset:"Astro Offset (min)",condition_fixed_time:"Fixed Time",condition_astro:"Astro",condition_fixed_if_before_astro:"Fixed if before Astro",condition_astro_if_before_fixed:"Astro if before Fixed",condition_fixed_if_after_astro:"Fixed if after Astro",condition_astro_if_after_fixed:"Astro if after Fixed",condition_earliest:"Earliest",condition_latest:"Latest",or:"or",if_before:"if before",if_after:"if after",device_mode_hint_bsl:"This device supports Switch and Status LED color modes via the CCU WebUI.",device_mode_hint_rgbw:"This device supports RGBW color modes via the CCU WebUI.",device_mode_hint_lock:"This device supports door lock modes via the CCU WebUI.",weekly_program:"Weekly Program",weekly_program_enabled:"Weekly program is active",weekly_program_disabled:"Weekly program is inactive",weekly_program_enable_failed:"Failed to enable/disable weekly program.",weekly_program_enabled_toast:"Weekly program enabled.",weekly_program_disabled_toast:"Weekly program disabled.",lock_mode:"Entry Type",lock_mode_door_lock:"Door Lock Drive",lock_mode_user_permission:"User Permission",lock_action:"Action",lock_action_lock_autorelock_end:"Lock + Auto-Relock end",lock_action_lock_autorelock_start:"Lock + Auto-Relock start",lock_action_unlock_autorelock_end:"Unlock + Auto-Relock end",lock_action_autorelock_end:"Auto-Relock end",lock_permission:"Permission",permission_granted:"Granted",permission_not_granted:"Not granted",schedule_enabled:"Enabled",schedule_disabled:"Disabled"},add_link:{title:"New Direct Link",step_channel:"Step 1/3 — Select Channel",step_peer:"Step 2/3 — Select Partner",step_confirm:"Step 3/3 — Confirm",select_channel:"Select a channel from this device:",select_role:"Role of selected channel:",role_sender:"Sender (sends commands)",role_receiver:"Receiver (receives commands)",search_devices:"Search devices...",no_compatible:"No compatible channels found.",link_name:"Link name (optional)",create:"Create Link",create_success:"Link created successfully.",create_failed:"Failed to create link.",next:"Next",back:"Back"},tabs:{devices:"Devices",integration:"Integration",ccu:"OpenCCU",firmware:"Device Firmware"},integration:{system_health:"System Health",central_state:"Central State",health_score:"Health Score",device_statistics:"Device Statistics",total_devices:"Total Devices",unreachable:"Unreachable",firmware_updatable:"Firmware Updatable",total_short:"total",unreachable_short:"unreachable",radio_levels:"Duty Cycle / Carrier Sense",loom_diagnostics_hint:"System health, command throttling and incidents live in the OpenCCU-Loom Config UI under Diagnostics — there they cover every CCU the daemon serves, not just this config entry.",command_throttle:"Command Throttle",enabled:"Enabled",interval:"Interval",queue_size:"Queue Size",throttled:"Throttled",burst_count:"Burst Count",incidents:"Incidents",no_incidents:"No incidents recorded.",clear_incidents:"Clear Incidents",clear_incidents_title:"Clear Incidents",clear_incidents_text:"Delete all recorded incidents? This cannot be undone.",incidents_cleared:"Incidents cleared.",clear:"Clear",clear_cache:"Clear Cache",clear_cache_title:"Clear Cache",clear_cache_text:"Clear all cached data? The integration will re-fetch data from the CCU.",cache_cleared:"Cache cleared.",actions:"Actions",refresh:"Refresh",action_failed:"Action failed."},ccu:{tab_general:"General",tab_pairing:"Device Pairing",tab_messages:"Messages",tab_signal:"Signal Quality",tab_firmware:"Firmware",no_inbox_devices:"No new devices in inbox.",no_service_messages:"No service messages.",no_alarm_messages:"No alarm messages.",system_information:"System Information",name:"Name",model:"Model",version:"Version",serial:"Serial",hostname:"Hostname",ccu_type:"CCU Type",interfaces:"Interfaces",auth_enabled:"Authentication",backup_exists:"Backup available",hub_messages:"Hub Messages",service_messages:"Service Messages",alarm_messages:"Alarm Messages",inbox:"Inbox",address:"Address",device_type:"Device Type",device_name:"Device Name",accept:"Accept",accept_device_title:"Accept Device",accept_device_text:"Accept device {device} into the system?",accept_device_success:"Device {device} accepted.",message:"Message",msg_type:"Type",timestamp:"Timestamp",counter_label:"Count",acknowledge:"Acknowledge",message_acknowledged:"Message acknowledged.",description:"Description",last_trigger:"Last Trigger",install_mode:"Install Mode",active:"Active",inactive:"Inactive",remaining_seconds:"{seconds}s remaining",activate:"Activate",install_mode_title:"Activate Install Mode",install_mode_text:"Activate install mode for {interface}? The CCU will accept new devices for 60 seconds.",install_mode_activated:"Install mode activated for {interface}.",signal_quality:"Signal Quality",device:"Device",interface:"Interface",reachable:"Reachable",signal:"Signal",rssi_device:"RSSI Device",rssi_peer:"RSSI Peer",battery:"Battery",low:"Low",ok:"OK",firmware_overview:"Firmware Overview",updatable:"updatable",current_fw:"Current",available_fw:"Available",state:"State",refresh_firmware:"Refresh Firmware Data",firmware_refreshed:"Firmware data refreshed.",actions:"Actions",refresh:"Refresh",create_backup:"Create Backup",create_backup_title:"Create CCU Backup",create_backup_text:"Create a backup of the CCU configuration? This may take a moment.",backup_running:"Creating backup...",backup_success:"Backup created: {filename} ({size} MB)",backup_failed:"Failed to create backup.",action_failed:"Action failed.",filter_devices:"Filter devices...",filter_all:"All",filter_result:"{count} of {total} devices",update_firmware:"Update",update_firmware_confirm:"Update firmware for {device}?",update_firmware_success:"Firmware update triggered for {device}",update_firmware_failed:"Firmware update failed"},permissions:{read_only_notice:"You have read-only access. Contact an admin for edit permissions.",schedule_edit_required:"Schedule editing permission required.",device_config_required:"Device configuration permission required.",device_links_required:"Device link management permission required."},config_form:{dst_start:"Start of daylight saving time",dst_end:"End of daylight saving time"},cross_validation:{max_must_be_gte_min:"Maximum must be greater than or equal to minimum.",level_must_be_in_range:"Level must be between minimum and maximum.",hi_must_be_gte_lo:"Upper threshold must be greater than or equal to lower threshold."},loom_editor:{loading:"Loading the device editor…",unavailable:"This openccu-loom daemon does not provide the device editor. Update the daemon to configure devices here.",load_failed:"The device editor could not be loaded: {error}",link_page_fallback:"This openccu-loom version edits link profiles and new direct links only in its own UI; from 0.111.0 on they open here. Showing the device's links instead.",unsupported_route:"This page of the device editor is not available in Home Assistant.",reload_hint:"The device editor was updated. Reload the page to use the new version.",reload:"Reload"},feature_overview:{title:"Backend features",show:"Show all features",system:"Your system",features:"Features",compare_all:"Compare all systems",variant:"System",variant_unknown:"Unknown",path:"Connection",backend:"Backend",version:"Version",interfaces:"Interfaces",value_change:"System variable push (ValueChange)",value_change_yes:"Supported",value_change_no:"Not supported",feature:"Feature",state:"On this system",supported:"Supported",conditional:"Under conditions",unsupported:"Not supported",every_seconds:"every {seconds} s",available:"Available",available_of:"{available} of {total}",delivery_label:"Pushed / polled",push_poll_count:"{push} / {poll}",delivery:{push:"Push",poll:"Poll",hybrid:"Push + poll",on_demand:"On demand"},reasons:{not_supported_by_system:"Not supported",not_configured:"Not enabled",not_ready:"Not ready yet",probe_failed:"Not offered by the CCU",missing_scope:"Permission missing",addon_not_running:"Add-on not running"},groups:{hub:"Hub",system:"System",device:"Devices",taxonomy:"Rooms & functions",heating_groups:"Heating groups",install_mode:"Teach-in",radio:"Radio",loom:"openccu-loom",other:"Other"},unlock:{config:"Turn on the option “{name}”",path:"Also available: {path}",variants:"Offered by: {variants}",addon:"Add-on “{name}” running",scope:"Permission “{name}”",requires:"Requires: {name}"},config:{enable_sysvar_scan:"Enable system variable import",enable_program_scan:"Enable program import",sysvar_value_change:"Experimental features: SYSVAR_VALUE_CHANGE",mqtt:"Enable MQTT"}},firmware_files:{title:"Device firmware files",description:"The files the CCU stores and offers its devices. Storing a file does not update a device; the CCU transfers it first.",upload:"Upload file",uploading:"Uploading...",empty:"The CCU stores no device firmware files.",device_type:"Device type",version:"Version",min_system_version:"CCU firmware from",changelog:"Changelog",no_changelog:"This file has no changelog.",delete:"Delete",deleting:"Deleting...",delete_title:"Delete firmware file",delete_text:"Delete the firmware {version} for {name} from the CCU? Firmware already installed on devices stays.",deleted:"Firmware {version} for {name} deleted.",stored:"Firmware {version} for {name} stored on the CCU.",refresh_failed:"These interfaces take it up only at their next start: {interfaces}.",offers_title:"Newer firmware from eQ-3",offers_description:"The search asks eQ-3's server and sends the firmware version of the CCU, and the device type of a file you fetch.",search:"Search at eQ-3",searching:"Searching...",no_offers:"eQ-3 has no newer firmware for your devices.",installed_version:"Installed",devices:"Devices",already_stored:"On the CCU",fetch:"Fetch",fetching:"Fetching...",errors:{not_an_archive:"This is not a firmware file: a .tgz file from eQ-3 is expected.",no_info:"The file does not name the device type it is for.",no_firmware:"The file contains no firmware.",too_large:"The file is too large.",needs_newer_system:"The file needs CCU firmware {version} or newer.",refused_by_system:"The CCU refused the file.",source_unavailable:"eQ-3's firmware server cannot be reached."}}},de:{common:{back:"Zurück",loading:"Laden...",save:"Speichern",cancel:"Abbrechen",yes:"Ja",no:"Nein",retry:"Erneut versuchen",close:"Schließen",file_too_large:"Die Datei ist für einen Import zu groß.",error_loading:"Fehler beim Laden."},device_list:{title:"Homematic Gerätekonfiguration",select_ccu:"CCU",select_placeholder:"CCU auswählen...",search_placeholder:"Geräte suchen...",no_entry_selected:"Bitte eine CCU auswählen, um Geräte anzuzeigen.",no_entry_hint:"Wählen Sie oben eine CCU aus, um deren Geräte anzuzeigen.",no_devices:"Keine konfigurierbaren Geräte gefunden.",channels:"Kanäle",unreachable:"Nicht erreichbar",reachable:"Erreichbar",low_battery:"Batterie schwach",config_pending:"Konfiguration ausstehend",sort_by:"Sortieren nach",sort_name:"Name",sort_address:"Adresse",sort_model:"Modell"},device_detail:{address:"Adresse",firmware:"Firmware",channel:"Kanal",configure_master:"MASTER konfigurieren",no_master_config:"Keine MASTER-Konfiguration verfügbar.",not_found:"Gerät nicht gefunden.",yes:"Ja",no:"Nein",reachable:"Erreichbar",unreachable:"Nicht erreichbar",export:"Exportieren",import:"Importieren",export_success:"Konfiguration erfolgreich exportiert.",export_failed:"Export der Konfiguration fehlgeschlagen.",import_confirm_title:"Konfiguration importieren",import_confirm_text:"Diese {count} Wert(e) der Datei in den Kanal {channel} schreiben?",import_success:"Konfiguration erfolgreich importiert.",import_failed:"Import der Konfiguration fehlgeschlagen.",import_validation_failed:"Import-Validierung fehlgeschlagen.",show_history:"Änderungsverlauf",show_links:"Direktverknüpfungen",show_schedules:"Zeitpläne",rssi_device:"RSSI Gerät",rssi_peer:"RSSI Peer",dutycycle:"DC-Limit",low_bat:"Batterie schwach",unreach:"Erreichbarkeit",config_pending_label:"Konfig. ausstehend",device_config:"Gerätekonfiguration",virtual:"Virtuell",copy:"Kopieren",copied:"In die Zwischenablage kopiert.",copy_failed:"Kopieren fehlgeschlagen.",schedule_channel_hint:"Wird über Zeitpläne verwaltet",edit_schedule:"Zeitplan bearbeiten"},form_parameter:{toggle_on:"Ein",toggle_off:"Aus",custom_value:"Wert eingeben",auto_detect:"Auto-Erkennung",detecting:"Erkennung läuft...",detect_failed:"Erkennung fehlgeschlagen"},time_selector:{base:"Basis",factor:"Faktor",unit:"Zeiteinheit",value:"Wert",unit_inactive:"Nicht aktiv",unit_100ms:"100 Millisekunden",unit_seconds:"Sekunden",unit_5seconds:"5-Sekunden-Schritte",unit_10seconds:"10-Sekunden-Schritte",unit_minutes:"Minuten",unit_5minutes:"5-Minuten-Schritte",unit_10minutes:"10-Minuten-Schritte",unit_hours:"Stunden",permanent:"Dauerhaft"},channel_config:{save:"Speichern",saving:"Speichern...",discard:"Änderungen verwerfen",reset_defaults:"Standardwerte laden",confirm_save_title:"Änderungen speichern",confirm_save_text:"{count} Änderung(en) auf das Gerät anwenden?",unsaved_title:"Ungespeicherte Änderungen",unsaved_warning:"Es gibt ungespeicherte Änderungen. Verwerfen und zurückgehen?",save_success:"Änderungen erfolgreich gespeichert.",save_failed:"Fehler beim Speichern der Änderungen.",validation_failed:"Validierung fehlgeschlagen. Bitte die markierten Felder prüfen.",undo:"Rückgängig",redo:"Wiederherstellen",expert_mode:"Expertenmodus",expert_mode_hint:"Erweiterte Parameter anzeigen"},change_history:{title:"Änderungsverlauf",empty:"Keine Konfigurationsänderungen aufgezeichnet.",source_manual_hint:"Manuell über die Konfigurationsoberfläche geändert",source_import_hint:"Über einen Konfigurationsimport eingespielt",source_copy_hint:"Von einem anderen Kanal kopiert",clear:"Verlauf löschen",clear_confirm_title:"Verlauf löschen",clear_confirm_text:"Alle Verlaufseinträge löschen? Dies kann nicht rückgängig gemacht werden.",clear_success:"Verlauf gelöscht ({count} Einträge entfernt).",clear_failed:"Fehler beim Löschen des Verlaufs.",source_manual:"Manuell",source_import:"Import",source_copy:"Kopie",parameters_changed:"{count} Parameter geändert"},device_links:{title:"Direktverknüpfungen",subtitle:"Direktverknüpfungen für {device}",empty:"Keine Direktverknüpfungen konfiguriert.",empty_hint:"Erstellen Sie eine neue Verknüpfung, um Geräte direkt miteinander zu verbinden.",add_link:"Neue Verknüpfung",outgoing:"Ausgehend",incoming:"Eingehend",configure:"Konfigurieren",delete:"Löschen",delete_confirm_title:"Verknüpfung löschen",delete_confirm_text:"Direktverknüpfung von {sender} nach {receiver} entfernen? Die Geräte kommunizieren dann nicht mehr direkt.",delete_success:"Verknüpfung erfolgreich gelöscht.",delete_failed:"Fehler beim Löschen der Verknüpfung.",channel_group:"Kanal {channel}",sort_by:"Sortieren nach",sort_channel:"Kanal",sort_sender:"Sender",sort_receiver:"Empfänger"},link_config:{title:"Link-Konfiguration",sender:"Sender",receiver:"Empfänger",save_success:"Link-Konfiguration gespeichert.",save_failed:"Fehler beim Speichern der Link-Konfiguration.",discard:"Änderungen verwerfen",confirm_save_title:"Link-Änderungen speichern",confirm_save_text:"{count} Änderung(en) auf diese Verknüpfung anwenden?",unsaved_title:"Ungespeicherte Änderungen",unsaved_warning:"Es gibt ungespeicherte Änderungen. Verwerfen und zurückgehen?",receiver_params:"Empfänger-Parameter",sender_params:"Sender-Parameter",no_params:"Keine konfigurierbaren Parameter für diese Verknüpfung.",profile:"Profil",short_keypress:"Kurzer Tastendruck",long_keypress:"Langer Tastendruck",last_value:"Letzter Wert",custom_time:"Benutzerdefiniert",test_profile:"Profil testen",test_profile_confirm:"Die Werte des Profils „{profile}“ in die Verknüpfung {sender} → {receiver} schreiben? Sie bleiben im Gerät, bis andere Werte geschrieben werden.",test_profile_success:"Profil erfolgreich angewendet",test_profile_failed:"Profil konnte nicht angewendet werden"},device_schedule:{title:"Zeitpläne",subtitle:"Zeitpläne für {device}",select_device:"Gerät auswählen...",no_devices:"Keine Geräte mit Zeitplan-Unterstützung gefunden.",schedule_type_climate:"Heizung",schedule_type_default:"Gerät",profile:"Profil",active_profile:"Aktives Profil",weekdays:"Mo,Di,Mi,Do,Fr,Sa,So",weekday_monday:"Montag",weekday_tuesday:"Dienstag",weekday_wednesday:"Mittwoch",weekday_thursday:"Donnerstag",weekday_friday:"Freitag",weekday_saturday:"Samstag",weekday_sunday:"Sonntag",base_temperature:"Basistemperatur",temperature:"Temperatur",time:"Uhrzeit",from:"Von",to:"Bis",add_period:"Zeitraum hinzufügen",delete_period:"Löschen",save:"Speichern",saving:"Speichern...",save_success:"Zeitplan erfolgreich gespeichert.",save_failed:"Fehler beim Speichern des Zeitplans.",load_failed:"Fehler beim Laden des Zeitplans.",reload:"Vom Gerät laden",reload_success:"Gerätekonfiguration neu geladen.",reload_failed:"Fehler beim Laden der Gerätekonfiguration.",export:"Exportieren",import:"Importieren",import_confirm_title:"Zeitplan importieren",import_confirm_text:"Den gesamten Zeitplan von {device} durch die {count} Einträge dieser Datei ersetzen?",import_confirm_climate:"Den Zeitplan von {device}, Profil {profile}, durch die Woche dieser Datei ersetzen?",import_lock_entries:"Diese Einträge wirken auf das Schloss oder auf Benutzerberechtigungen:",import_success:"Zeitplan importiert.",import_failed:"Fehler beim Importieren des Zeitplans.",no_schedule_data:"Keine Zeitplan-Daten verfügbar.",click_to_edit:"Klicken Sie auf einen Zeitabschnitt, um den Zeitplan zu bearbeiten",copy_schedule:"Zeitplan kopieren",paste_schedule:"Zeitplan einfügen",edit:"{weekday} bearbeiten",add_time_block:"+ Zeitblock hinzufügen",edit_slot:"Bearbeiten",save_all:"Alle speichern",discard:"Verwerfen",keep_editing:"Weiter bearbeiten",unsaved_changes:"Ungespeicherte Änderungen",confirm_discard_changes:"Sie haben ungespeicherte Änderungen. Möchten Sie diese verwerfen?",save_slot:"Übernehmen",cancel_slot_edit:"Abbrechen",remove_slot:"Entfernen",undo_shortcut:"Rückgängig (Strg+Z)",redo_shortcut:"Wiederholen (Strg+Y)",warnings_title:"Validierungswarnungen",base_temperature_description:"Temperatur für nicht geplante Zeiträume",temperature_periods:"Temperaturperioden",invalid_schedule:"Ungültiger Zeitplan: {error}",validation_block_end_before_start:"Block {block}: Die Endzeit liegt vor der Startzeit",validation_block_zero_duration:"Block {block}: Der Block hat keine Dauer",validation_invalid_start_time:"Block {block}: Ungültige Startzeit",validation_invalid_end_time:"Block {block}: Ungültige Endzeit",validation_temp_out_of_range:"Block {block}: Temperatur außerhalb des Bereichs ({min}-{max}°C)",validation_invalid_slot_count:"Ungültige Anzahl an Slots: {count} (erwartet 13)",validation_invalid_slot_key:"Ungültiger Slot-Schlüssel: {key} (muss eine Ganzzahl 1-13 sein)",validation_missing_slot:"Slot {slot} fehlt",validation_slot_missing_values:"Slot {slot} fehlt ENDTIME oder TEMPERATURE",validation_slot_time_backwards:"Slot {slot}: Zeit läuft rückwärts: {time}",validation_slot_time_exceeds_day:"Slot {slot}: Zeit überschreitet 24:00: {time}",validation_last_slot_must_end:"Der letzte Slot muss um 24:00 enden",validation_schedule_must_be_object:"Zeitplandaten müssen ein Objekt sein",validation_missing_weekday:"Fehlender Wochentag: {weekday}",validation_invalid_weekday_data:"Ungültige Daten für {weekday}",validation_weekday_error:"{weekday}: {details}",entries:"{count} Einträge",max_entries:"Max. Einträge: {max}",level:"Wert",duration:"Dauer",condition:"Bedingung",target_channel:"Zielkanal",add_event:"Ereignis hinzufügen",edit_event:"Ereignis bearbeiten",delete_event:"Ereignis löschen",confirm_delete:"Möchten Sie dieses Ereignis wirklich löschen?",invalid_time:"Ungültige Uhrzeit. Bitte als HH:MM eingeben, z. B. 07:30.",weekdays_label:"Wochentage",level_on:"Ein",level_off:"Aus",permanent_on:"Dauerhaft",show_more:"Mehr anzeigen",show_less:"Weniger anzeigen",slat:"Lamellenposition",ramp_time:"Rampenzeit",astro_sunrise:"Sonnenaufgang",astro_sunset:"Sonnenuntergang",astro_offset:"Astro-Offset (Min.)",condition_fixed_time:"Feste Zeit",condition_astro:"Astro",condition_fixed_if_before_astro:"Fest wenn vor Astro",condition_astro_if_before_fixed:"Astro wenn vor Fest",condition_fixed_if_after_astro:"Fest wenn nach Astro",condition_astro_if_after_fixed:"Astro wenn nach Fest",condition_earliest:"Frühester",condition_latest:"Spätester",or:"oder",if_before:"wenn vor",if_after:"wenn nach",device_mode_hint_bsl:"Dieses Gerät unterstützt Schalt- und Status-LED-Farbmodi über die CCU-WebUI.",device_mode_hint_rgbw:"Dieses Gerät unterstützt RGBW-Farbmodi über die CCU-WebUI.",device_mode_hint_lock:"Dieses Gerät unterstützt Türschloss-Modi über die CCU-WebUI.",weekly_program:"Wochenprogramm",weekly_program_enabled:"Wochenprogramm ist aktiv",weekly_program_disabled:"Wochenprogramm ist inaktiv",weekly_program_enable_failed:"Fehler beim Aktivieren/Deaktivieren des Wochenprogramms.",weekly_program_enabled_toast:"Wochenprogramm aktiviert.",weekly_program_disabled_toast:"Wochenprogramm deaktiviert.",lock_mode:"Zeitpunkt-Typ",lock_mode_door_lock:"Türschlossantrieb",lock_mode_user_permission:"Benutzerberechtigung",lock_action:"Aktion",lock_action_lock_autorelock_end:"Verriegeln + Auto-Relock Ende",lock_action_lock_autorelock_start:"Verriegeln + Auto-Relock Beginn",lock_action_unlock_autorelock_end:"Entriegeln + Auto-Relock Ende",lock_action_autorelock_end:"Auto-Relock Ende",lock_permission:"Berechtigung",permission_granted:"Erteilt",permission_not_granted:"Nicht erteilt",schedule_enabled:"Aktiviert",schedule_disabled:"Deaktiviert"},add_link:{title:"Neue Direktverknüpfung",step_channel:"Schritt 1/3 — Kanal wählen",step_peer:"Schritt 2/3 — Partner wählen",step_confirm:"Schritt 3/3 — Bestätigen",select_channel:"Kanal dieses Geräts auswählen:",select_role:"Rolle des gewählten Kanals:",role_sender:"Sender (sendet Kommandos)",role_receiver:"Empfänger (empfängt Kommandos)",search_devices:"Geräte suchen...",no_compatible:"Keine kompatiblen Kanäle gefunden.",link_name:"Verknüpfungsname (optional)",create:"Verknüpfung erstellen",create_success:"Verknüpfung erfolgreich erstellt.",create_failed:"Fehler beim Erstellen der Verknüpfung.",next:"Weiter",back:"Zurück"},tabs:{devices:"Geräte",integration:"Integration",ccu:"OpenCCU",firmware:"Geräte-Firmware"},integration:{system_health:"Systemzustand",central_state:"Zentralenstatus",health_score:"Gesundheitswert",device_statistics:"Gerätestatistik",total_devices:"Geräte gesamt",unreachable:"Nicht erreichbar",firmware_updatable:"Firmware aktualisierbar",total_short:"gesamt",unreachable_short:"nicht erreichbar",radio_levels:"Duty Cycle / Carrier Sense",loom_diagnostics_hint:"Systemzustand, Befehlsdrosselung und Störungen finden Sie in der OpenCCU-Loom-Konfigurationsoberfläche unter Diagnose — dort für alle CCUs des Daemons, nicht nur für diesen Eintrag.",command_throttle:"Befehlsdrosselung",enabled:"Aktiviert",interval:"Intervall",queue_size:"Warteschlange",throttled:"Gedrosselt",burst_count:"Burst-Anzahl",incidents:"Vorfälle",no_incidents:"Keine Vorfälle aufgezeichnet.",clear_incidents:"Vorfälle löschen",clear_incidents_title:"Vorfälle löschen",clear_incidents_text:"Alle aufgezeichneten Vorfälle löschen? Dies kann nicht rückgängig gemacht werden.",incidents_cleared:"Vorfälle gelöscht.",clear:"Löschen",clear_cache:"Cache leeren",clear_cache_title:"Cache leeren",clear_cache_text:"Alle zwischengespeicherten Daten löschen? Die Integration holt die Daten erneut von der CCU.",cache_cleared:"Cache geleert.",actions:"Aktionen",refresh:"Aktualisieren",action_failed:"Aktion fehlgeschlagen."},ccu:{tab_general:"Allgemein",tab_pairing:"Geräte anlernen",tab_messages:"Meldungen",tab_signal:"Signalqualität",tab_firmware:"Firmware",no_inbox_devices:"Keine neuen Geräte im Posteingang.",no_service_messages:"Keine Servicemeldungen.",no_alarm_messages:"Keine Alarmmeldungen.",system_information:"Systeminformationen",name:"Name",model:"Modell",version:"Version",serial:"Seriennummer",hostname:"Hostname",ccu_type:"CCU-Typ",interfaces:"Schnittstellen",auth_enabled:"Authentifizierung",backup_exists:"Backup vorhanden",hub_messages:"Hub-Meldungen",service_messages:"Servicemeldungen",alarm_messages:"Alarmmeldungen",inbox:"Posteingang",address:"Adresse",device_type:"Gerätetyp",device_name:"Gerätename",accept:"Annehmen",accept_device_title:"Gerät annehmen",accept_device_text:"Gerät {device} in das System übernehmen?",accept_device_success:"Gerät {device} angenommen.",message:"Meldung",msg_type:"Typ",timestamp:"Zeitstempel",counter_label:"Anzahl",acknowledge:"Quittieren",message_acknowledged:"Meldung quittiert.",description:"Beschreibung",last_trigger:"Letzter Auslöser",install_mode:"Anlernmodus",active:"Aktiv",inactive:"Inaktiv",remaining_seconds:"Noch {seconds}s",activate:"Aktivieren",install_mode_title:"Anlernmodus aktivieren",install_mode_text:"Anlernmodus für {interface} aktivieren? Die CCU akzeptiert 60 Sekunden lang neue Geräte.",install_mode_activated:"Anlernmodus für {interface} aktiviert.",signal_quality:"Signalqualität",device:"Gerät",interface:"Schnittstelle",reachable:"Erreichbar",signal:"Signal",rssi_device:"RSSI Gerät",rssi_peer:"RSSI Peer",battery:"Batterie",low:"Schwach",ok:"OK",firmware_overview:"Firmware-Übersicht",updatable:"aktualisierbar",current_fw:"Aktuell",available_fw:"Verfügbar",state:"Status",refresh_firmware:"Firmware-Daten aktualisieren",firmware_refreshed:"Firmware-Daten aktualisiert.",actions:"Aktionen",refresh:"Aktualisieren",create_backup:"Backup erstellen",create_backup_title:"CCU-Backup erstellen",create_backup_text:"Ein Backup der CCU-Konfiguration erstellen? Dies kann einen Moment dauern.",backup_running:"Backup wird erstellt...",backup_success:"Backup erstellt: {filename} ({size} MB)",backup_failed:"Fehler beim Erstellen des Backups.",action_failed:"Aktion fehlgeschlagen.",filter_devices:"Geräte filtern...",filter_all:"Alle",filter_result:"{count} von {total} Geräten",update_firmware:"Aktualisieren",update_firmware_confirm:"Firmware für {device} aktualisieren?",update_firmware_success:"Firmware-Update für {device} gestartet",update_firmware_failed:"Firmware-Update fehlgeschlagen"},permissions:{read_only_notice:"Sie haben nur Lesezugriff. Wenden Sie sich an einen Administrator für Bearbeitungsrechte.",schedule_edit_required:"Berechtigung zur Zeitplanbearbeitung erforderlich.",device_config_required:"Berechtigung zur Gerätekonfiguration erforderlich.",device_links_required:"Berechtigung zur Verwaltung von Direktverknüpfungen erforderlich."},config_form:{dst_start:"Beginn der Sommerzeit",dst_end:"Ende der Sommerzeit"},cross_validation:{max_must_be_gte_min:"Maximum muss größer oder gleich dem Minimum sein.",level_must_be_in_range:"Level muss zwischen Minimum und Maximum liegen.",hi_must_be_gte_lo:"Oberer Schwellwert muss größer oder gleich dem unteren Schwellwert sein."},loom_editor:{loading:"Geräte-Editor wird geladen …",unavailable:"Dieser openccu-loom-Daemon stellt den Geräte-Editor nicht bereit. Aktualisiere den Daemon, um Geräte hier zu konfigurieren.",load_failed:"Der Geräte-Editor konnte nicht geladen werden: {error}",link_page_fallback:"Diese openccu-loom-Version bearbeitet Linkprofile und neue Direktverknüpfungen nur in der eigenen Oberfläche; ab 0.111.0 öffnen sie sich hier. Angezeigt werden stattdessen die Verknüpfungen des Geräts.",unsupported_route:"Diese Seite des Geräte-Editors ist in Home Assistant nicht verfügbar.",reload_hint:"Der Geräte-Editor wurde aktualisiert. Lade die Seite neu, um die neue Version zu verwenden.",reload:"Neu laden"},feature_overview:{title:"Backend-Funktionen",show:"Alle Funktionen anzeigen",system:"Ihr System",features:"Funktionen",compare_all:"Alle Systeme vergleichen",variant:"System",variant_unknown:"Unbekannt",path:"Verbindung",backend:"Backend",version:"Version",interfaces:"Schnittstellen",value_change:"Systemvariablen-Push (ValueChange)",value_change_yes:"Unterstützt",value_change_no:"Nicht unterstützt",feature:"Funktion",state:"Auf diesem System",supported:"Unterstützt",conditional:"Unter Bedingungen",unsupported:"Nicht unterstützt",every_seconds:"alle {seconds} s",available:"Verfügbar",available_of:"{available} von {total}",delivery_label:"Gepusht / abgefragt",push_poll_count:"{push} / {poll}",delivery:{push:"Push",poll:"Abfrage",hybrid:"Push + Abfrage",on_demand:"Bei Bedarf"},reasons:{not_supported_by_system:"Nicht unterstützt",not_configured:"Nicht aktiviert",not_ready:"Noch nicht bereit",probe_failed:"Von der CCU nicht angeboten",missing_scope:"Berechtigung fehlt",addon_not_running:"Add-on läuft nicht"},groups:{hub:"Hub",system:"System",device:"Geräte",taxonomy:"Räume & Gewerke",heating_groups:"Heizgruppen",install_mode:"Anlernen",radio:"Funk",loom:"openccu-loom",other:"Sonstige"},unlock:{config:"Option „{name}“ einschalten",path:"Auch verfügbar: {path}",variants:"Angeboten von: {variants}",addon:"Add-on „{name}“ läuft",scope:"Berechtigung „{name}“",requires:"Erfordert: {name}"},config:{enable_sysvar_scan:"Systemvariablen-Import aktivieren",enable_program_scan:"Programm-Import aktivieren",sysvar_value_change:"Experimentelle Funktionen: SYSVAR_VALUE_CHANGE",mqtt:"MQTT aktivieren"}},firmware_files:{title:"Geräte-Firmwaredateien",description:"Die Dateien, die auf der CCU liegen und die sie ihren Geräten anbietet. Das Ablegen aktualisiert kein Gerät; die CCU überträgt die Datei erst.",upload:"Datei hochladen",uploading:"Wird hochgeladen...",empty:"Auf der CCU liegen keine Geräte-Firmwaredateien.",device_type:"Gerätetyp",version:"Version",min_system_version:"CCU-Firmware ab",changelog:"Änderungen",no_changelog:"Diese Datei hat kein Änderungsprotokoll.",delete:"Löschen",deleting:"Wird gelöscht...",delete_title:"Firmwaredatei löschen",delete_text:"Die Firmware {version} für {name} von der CCU löschen? Auf Geräten bereits installierte Firmware bleibt.",deleted:"Firmware {version} für {name} gelöscht.",stored:"Firmware {version} für {name} auf der CCU abgelegt.",refresh_failed:"Diese Schnittstellen übernehmen die Änderung erst beim nächsten Start: {interfaces}.",offers_title:"Neuere Firmware von eQ-3",offers_description:"Die Suche fragt den Server von eQ-3 und übermittelt die Firmware-Version der CCU, beim Abruf einer Datei auch den Gerätetyp.",search:"Bei eQ-3 suchen",searching:"Suche läuft...",no_offers:"eQ-3 hat keine neuere Firmware für deine Geräte.",installed_version:"Installiert",devices:"Geräte",already_stored:"Auf der CCU",fetch:"Abrufen",fetching:"Wird abgerufen...",errors:{not_an_archive:"Das ist keine Firmwaredatei: Erwartet wird eine .tgz-Datei von eQ-3.",no_info:"Die Datei nennt den Gerätetyp nicht, für den sie ist.",no_firmware:"Die Datei enthält keine Firmware.",too_large:"Die Datei ist zu groß.",needs_newer_system:"Die Datei braucht die CCU-Firmware {version} oder neuer.",refused_by_system:"Die CCU hat die Datei abgelehnt.",source_unavailable:"Der Firmware-Server von eQ-3 ist nicht erreichbar."}}}};function Rt(e,t=""){const i={};for(const[s,a]of Object.entries(e)){const e=t?`${t}.${s}`:s;"string"==typeof a?i[e]=a:"object"==typeof a&&null!==a&&Object.assign(i,Rt(a,e))}return i}const Ut=new Map;function Wt(e){if(Ut.has(e))return Ut.get(e);const t=Rt(Nt[e]??Nt.en);return Ut.set(e,t),t}function Bt(e,t,i){const s=Wt(e.config.language??"en"),a=s[t]??s[t.replace(/^panel\./,"")]??t;return i?function(e,t){const i=new Set;return e.replace(/\{(\w+)\}/g,(e,s)=>i.has(s)||!Object.hasOwn(t,s)?e:(i.add(s),String(t[s])))}(a,i):a}let Ft=class extends oe{constructor(){super(...arguments),this.entryId=""}updated(e){e.has("hass")&&this.hass&&this.classList.toggle("dark-theme",this.hass.themes?.darkMode??!1)}_l(e,t){return Bt(this.hass,e,t)}_handleClick(){this.dispatchEvent(new CustomEvent("device-selected",{detail:{device:this.device.address,interfaceId:this.device.interface_id},bubbles:!0,composed:!0}))}_handleKeydown(e){"Enter"!==e.key&&" "!==e.key||(e.preventDefault(),this._handleClick())}_handleIconError(e){e.target.style.display="none"}_renderMaintenanceIcons(e){return e&&0!==Object.keys(e).length?O`
      <div class="device-status">
        ${!0===e.unreach?O`<ha-icon
                class="status-badge unreachable"
                .icon=${"mdi:close-circle"}
                title="${this._l("device_list.unreachable")}"
                aria-label="${this._l("device_list.unreachable")}"
              ></ha-icon>`:!1===e.unreach?O`<ha-icon
                  class="status-badge reachable"
                  .icon=${"mdi:check-circle"}
                  title="${this._l("device_list.reachable")}"
                  aria-label="${this._l("device_list.reachable")}"
                ></ha-icon>`:j}
        ${!0===e.low_bat?O`<ha-icon
                class="status-badge low-bat"
                .icon=${"mdi:battery-alert"}
                title="${this._l("device_list.low_battery")}"
                aria-label="${this._l("device_list.low_battery")}"
              ></ha-icon>`:j}
        ${!0===e.config_pending?O`<ha-icon
                class="status-badge config-pending"
                .icon=${"mdi:clock-alert-outline"}
                title="${this._l("device_list.config_pending")}"
                aria-label="${this._l("device_list.config_pending")}"
              ></ha-icon>`:j}
      </div>
    `:j}render(){const e=this.device;return e?O`
      <div
        class="device-card"
        role="button"
        tabindex="0"
        @click=${this._handleClick}
        @keydown=${this._handleKeydown}
      >
        ${e.device_icon?O`<img
                class="device-icon"
                src=${De(this.entryId,e.device_icon)}
                alt=""
                @error=${this._handleIconError}
              />`:j}
        <div class="device-main">
          <div class="device-name">${e.name}</div>
          <div class="device-model">${e.model}</div>
        </div>
        <div class="device-meta">
          <span class="device-address">${e.address}</span>
          <span class="device-channels">
            ${e.channels.length} ${this._l("device_list.channels")}
          </span>
        </div>
        ${this._renderMaintenanceIcons(e.maintenance)}
        <ha-icon class="device-arrow" .icon=${"mdi:chevron-right"}></ha-icon>
      </div>
    `:j}static{this.styles=n`
    :host {
      display: block;
    }

    .device-card {
      display: flex;
      align-items: center;
      padding: 12px 8px;
      cursor: pointer;
      border-bottom: 1px solid var(--divider-color, #e0e0e0);
      transition: background-color 0.1s;
    }

    .device-card:hover,
    .device-card:focus-visible {
      background-color: var(--secondary-background-color, #f5f5f5);
    }

    .device-card:focus-visible {
      outline: 2px solid var(--primary-color, #03a9f4);
      outline-offset: -2px;
    }

    .device-icon {
      height: 32px;
      width: 32px;
      object-fit: contain;
      flex-shrink: 0;
      margin-right: 4px;
    }

    :host(.dark-theme) .device-icon {
      filter: invert(1) hue-rotate(180deg);
    }

    .device-main {
      flex: 1;
      min-width: 0;
    }

    .device-name {
      font-size: 14px;
      font-weight: 500;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .device-model {
      font-size: 13px;
      color: var(--secondary-text-color);
      margin-top: 2px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .device-meta {
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      margin-right: 12px;
      font-size: 12px;
      color: var(--secondary-text-color);
    }

    .device-status {
      display: flex;
      gap: 4px;
      align-items: center;
      margin-right: 8px;
    }

    .status-badge {
      --ha-icon-display-size: 18px;
      cursor: default;
    }

    .status-badge.unreachable {
      color: var(--error-color, #db4437);
    }

    .status-badge.reachable {
      color: var(--success-color, #4caf50);
    }

    .status-badge.low-bat {
      color: var(--warning-color, #ff9800);
    }

    .status-badge.config-pending {
      color: var(--warning-color, #ff9800);
    }

    .device-arrow {
      --ha-icon-display-size: 18px;
      color: var(--secondary-text-color);
    }

    @media (max-width: 600px) {
      .device-card {
        flex-wrap: wrap;
      }

      .device-meta {
        flex-direction: row;
        gap: 8px;
        margin-right: 0;
        width: 100%;
        margin-top: 4px;
      }

      .device-arrow {
        display: none;
      }
    }
  `}};e([he({attribute:!1})],Ft.prototype,"hass",void 0),e([he()],Ft.prototype,"entryId",void 0),e([he({attribute:!1})],Ft.prototype,"device",void 0),Ft=e([we("hm-device-row")],Ft);let Vt=class extends oe{constructor(){super(...arguments),this.label="",this.sticky=!1,this.spaced=!1}render(){return O`<div class="header">${this.label}</div>`}static{this.styles=n`
    :host {
      display: block;
    }

    /* Padding rather than a margin: the virtualizer measures the row box to place it. */
    :host([spaced]) {
      padding-top: 16px;
    }

    :host([sticky]) {
      position: sticky;
      top: 0;
      z-index: 1;
    }

    .header {
      background: var(--primary-background-color, #fff);
      border-start-start-radius: var(--ha-card-border-radius, var(--ha-border-radius-lg, 16px));
      border-start-end-radius: var(--ha-card-border-radius, var(--ha-border-radius-lg, 16px));
      border-bottom: 1px solid var(--divider-color);
      padding: 8px 10px;
      margin-bottom: 4px;
      font-size: 14px;
      font-weight: 500;
      color: var(--secondary-text-color);
      text-transform: uppercase;
    }
  `}};e([he()],Vt.prototype,"label",void 0),e([he({type:Boolean,reflect:!0})],Vt.prototype,"sticky",void 0),e([he({type:Boolean,reflect:!0})],Vt.prototype,"spaced",void 0),Vt=e([we("hm-interface-header")],Vt);let Ot=class extends oe{constructor(){super(...arguments),this.entryId="",this._devices=[],this._loading=!1,this._searchQuery="",this._sortColumn="name",this._sortAsc=!0,this._error="",this._rowRenderer=(e,t)=>"header"===e.type?O`<hm-interface-header
        .label=${e.label}
        ?spaced=${t>0}
      ></hm-interface-header>`:O`<hm-device-row
      .hass=${this.hass}
      .entryId=${this.entryId}
      .device=${e.device}
    ></hm-device-row>`}updated(e){e.has("entryId")&&this.entryId&&this._fetchDevices()}async _fetchDevices(){if(this.entryId){this._loading=!0,this._error="";try{this._devices=await Ie(this.hass,this.entryId)}catch(e){this._error=Ee(e),this._devices=[]}finally{this._loading=!1}}}_l(e,t){return Bt(this.hass,e,t)}get _filteredDevices(){if(!this._searchQuery)return this._devices;const e=this._searchQuery.toLowerCase();return this._devices.filter(t=>t.name.toLowerCase().includes(e)||t.address.toLowerCase().includes(e)||t.model.toLowerCase().includes(e))}_setSortColumn(e){this._sortColumn===e?this._sortAsc=!this._sortAsc:(this._sortColumn=e,this._sortAsc=!0)}get _groupedDevices(){const e=this._sortAsc?1:-1,t=this._sortColumn,i=[...this._filteredDevices].sort((i,s)=>e*i[t].localeCompare(s[t])),s=new Map;for(const e of i){const t=e.interface_id.split("-").slice(1).join("-")||e.interface_id;s.has(t)||s.set(t,[]),s.get(t).push(e)}return s}get _rows(){const e=[];for(const[t,i]of this._groupedDevices){e.push({id:`header:${t}`,type:"header",label:t,interactive:!1});for(const t of i)e.push({id:`device:${t.interface_id}:${t.address}`,type:"device",device:t,interactive:!0})}return e}get _canVirtualize(){return void 0!==customElements.get("ha-list-virtualized")&&this._filteredDevices.length>100}render(){return O`
      ${this.entryId?O`
            <div class="search-bar">
              <ha-input
                .value=${this._searchQuery}
                @input=${e=>{this._searchQuery=e.target.value}}
                .placeholder=${this._l("device_list.search_placeholder")}
                aria-label=${this._l("device_list.search_placeholder")}
              ></ha-input>
            </div>
            <div class="sort-bar">
              <span class="sort-label">${this._l("device_list.sort_by")}:</span>
              <button
                class="sort-button ${"name"===this._sortColumn?"active":""}"
                @click=${()=>this._setSortColumn("name")}
              >
                ${this._l("device_list.sort_name")}
                ${"name"===this._sortColumn?O`<ha-icon
                      .icon=${this._sortAsc?"mdi:arrow-up":"mdi:arrow-down"}
                    ></ha-icon>`:j}
              </button>
              <button
                class="sort-button ${"address"===this._sortColumn?"active":""}"
                @click=${()=>this._setSortColumn("address")}
              >
                ${this._l("device_list.sort_address")}
                ${"address"===this._sortColumn?O`<ha-icon
                      .icon=${this._sortAsc?"mdi:arrow-up":"mdi:arrow-down"}
                    ></ha-icon>`:j}
              </button>
              <button
                class="sort-button ${"model"===this._sortColumn?"active":""}"
                @click=${()=>this._setSortColumn("model")}
              >
                ${this._l("device_list.sort_model")}
                ${"model"===this._sortColumn?O`<ha-icon
                      .icon=${this._sortAsc?"mdi:arrow-up":"mdi:arrow-down"}
                    ></ha-icon>`:j}
              </button>
            </div>
          `:j}
      ${this._loading?O`<div class="skeleton-container">
            ${[1,2,3,4,5].map(()=>O`<div class="skeleton-card"></div>`)}
          </div>`:this._error?O`<div class="error">
              ${this._error}
              <br />
              <ha-button outlined @click=${this._fetchDevices}>
                ${this._l("common.retry")}
              </ha-button>
            </div>`:this.entryId?0===this._filteredDevices.length?O`<div class="empty-state">${this._l("device_list.no_devices")}</div>`:this._canVirtualize?this._renderVirtualizedDevices():this._renderDeviceGroups():O`<div class="empty-state">${this._l("device_list.no_entry_selected")}</div>`}
    `}_renderVirtualizedDevices(){return O`
      <ha-card class="device-list-card">
        <ha-list-virtualized
          class="device-rows"
          .rows=${this._rows}
          .rowRenderer=${this._rowRenderer}
        ></ha-list-virtualized>
      </ha-card>
    `}_renderDeviceGroups(){return O`
      ${Array.from(this._groupedDevices.entries()).map(([e,t])=>O`
          <ha-card class="interface-group">
            <hm-interface-header sticky .label=${e}></hm-interface-header>
            ${t.map(e=>O`
                <hm-device-row
                  .hass=${this.hass}
                  .entryId=${this.entryId}
                  .device=${e}
                ></hm-device-row>
              `)}
          </ha-card>
        `)}
    `}static{this.styles=[Se,n`
      .search-bar {
        margin-bottom: 16px;
      }

      .search-bar ha-input {
        display: block;
        width: 100%;
      }

      .sort-bar {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 16px;
        flex-wrap: wrap;
      }

      .sort-label {
        font-size: 13px;
        color: var(--secondary-text-color);
      }

      .sort-button {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 4px 12px;
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 16px;
        background: none;
        color: var(--primary-text-color);
        font-size: 13px;
        cursor: pointer;
        transition:
          background-color 0.1s,
          border-color 0.1s;
      }

      .sort-button:hover {
        background-color: var(--secondary-background-color, #f5f5f5);
      }

      .sort-button.active {
        border-color: var(--primary-color, #03a9f4);
        color: var(--primary-color, #03a9f4);
        font-weight: 500;
      }

      .sort-button ha-icon {
        --ha-icon-display-size: 14px;
      }

      .interface-group {
        margin-bottom: 16px;
      }

      /* Rounds off the hover fill and the divider of the last row, which would
         otherwise paint over the card's bottom corners. The card itself cannot clip:
         that would make it a scroll container and break the sticky header. */
      .interface-group hm-device-row:last-child {
        overflow: hidden;
        border-end-start-radius: var(--ha-card-border-radius, var(--ha-border-radius-lg, 16px));
        border-end-end-radius: var(--ha-card-border-radius, var(--ha-border-radius-lg, 16px));
      }

      /* The virtualizer brings its own scroll container, so this card can clip. */
      .device-list-card {
        overflow: hidden;
      }

      /* The virtualizer needs a bounded height; the page itself no longer scrolls
         the list in this mode. Sized to leave room for the header, search and sort bars. */
      .device-rows {
        display: block;
        height: calc(100vh - 260px);
        min-height: 320px;
      }

      .skeleton-container {
        padding: 8px 0;
      }

      .skeleton-card {
        height: 56px;
        border-radius: 4px;
        background: linear-gradient(
          90deg,
          var(--divider-color) 25%,
          var(--secondary-background-color) 50%,
          var(--divider-color) 75%
        );
        background-size: 200% 100%;
        animation: skeleton-pulse 1.5s ease-in-out infinite;
        margin-bottom: 4px;
      }

      @keyframes skeleton-pulse {
        0% {
          background-position: 200% 0;
        }
        100% {
          background-position: -200% 0;
        }
      }
    `]}};e([he({attribute:!1})],Ot.prototype,"hass",void 0),e([he()],Ot.prototype,"entryId",void 0),e([_e()],Ot.prototype,"_devices",void 0),e([_e()],Ot.prototype,"_loading",void 0),e([_e()],Ot.prototype,"_searchQuery",void 0),e([_e()],Ot.prototype,"_sortColumn",void 0),e([_e()],Ot.prototype,"_sortAsc",void 0),e([_e()],Ot.prototype,"_error",void 0),Ot=e([we("hm-device-list")],Ot);const Ht=["border: none","border-radius: var(--ha-card-border-radius, 12px)","padding: 24px","max-width: 450px","width: calc(100% - 48px)","max-height: 90vh","overflow-y: auto","box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3)","font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif)","background: var(--card-background-color, var(--ha-card-background, #fff))","color: var(--primary-text-color, #212121)"].join("; "),jt=["padding: 8px 16px","border: none","border-radius: 4px","font-size: 14px","font-family: inherit","cursor: pointer"].join("; "),Kt=["width: 100%","padding: 8px 12px","border: 1px solid var(--divider-color, #e0e0e0)","border-radius: 4px","background: var(--card-background-color, #fff)","color: var(--primary-text-color, #212121)","font-size: 14px","font-family: inherit","box-sizing: border-box","margin-bottom: 24px"].join("; ");function Gt(e,t,i=""){const s=document.createElement(e);return s.style.cssText=t,s.textContent=i,s}function Yt(e,t,i){const s=document.activeElement,a=Gt("dialog",Ht);e.title&&a.append(Gt("h2","margin: 0 0 16px; font-size: 18px; font-weight: 500;",e.title)),e.text&&a.append(Gt("p",`margin: ${t.length>0?"0 0 16px":"0 0 24px"}; white-space: pre-line; line-height: 1.5; overflow-wrap: anywhere; color: var(--secondary-text-color, #727272);`,e.text)),a.append(...t);const r=e=>{a.close(),a.remove(),s?.focus(),i(e)},n=Gt("button",`${jt}; background: transparent; color: var(--primary-text-color, #212121)`,e.dismissText||"Cancel");n.className="dismiss",n.addEventListener("click",()=>r(!1));const o=Gt("button",`${jt}; background: ${e.destructive?"var(--error-color, #db4437)":"var(--primary-color, #03a9f4)"}; color: #fff`,e.confirmText||"OK");o.className="confirm",o.addEventListener("click",()=>r(!0));const l=Gt("div","display: flex; justify-content: flex-end; gap: 8px;");return l.append(n,o),a.append(l),a.addEventListener("cancel",e=>{e.preventDefault(),r(!1)}),document.body.appendChild(a),a.showModal(),{close:r}}function Zt(e,t){return new Promise(e=>{Yt(t,[],e)})}function qt(e,t){const i=new CustomEvent("hass-notification",{bubbles:!0,composed:!0,detail:t});e.dispatchEvent(i)}let Qt=class extends oe{constructor(){super(...arguments),this.entryId="",this.interfaceId="",this.deviceAddress="",this.editable=!0,this._device=null,this._hasSchedule=!1,this._loading=!0,this._error=""}updated(e){(e.has("entryId")||e.has("deviceAddress"))&&this.entryId&&this.deviceAddress&&this._fetchDevice(),e.has("hass")&&this.hass&&this.classList.toggle("dark-theme",this.hass.themes?.darkMode??!1)}async _fetchDevice(){this._loading=!0,this._error="";try{const[e,t]=await Promise.all([Ie(this.hass,this.entryId),Re(this.hass,this.entryId).catch(()=>[])]);this._device=e.find(e=>e.address===this.deviceAddress)??null,this._hasSchedule=t.some(e=>e.address===this.deviceAddress)}catch(e){this._error=Ee(e)}finally{this._loading=!1}}_l(e,t){return Bt(this.hass,e,t)}_handleBack(){this.dispatchEvent(new CustomEvent("back",{bubbles:!0,composed:!0}))}_handleChannelClick(e){this.dispatchEvent(new CustomEvent("channel-selected",{detail:{channel:e.address,interfaceId:this.interfaceId,channelType:e.channel_type,paramsetKey:"MASTER",deviceName:this._device?.name||this.deviceAddress},bubbles:!0,composed:!0}))}_handleShowHistory(){this.dispatchEvent(new CustomEvent("show-history",{detail:{device:this.deviceAddress},bubbles:!0,composed:!0}))}_handleShowLinks(){this.dispatchEvent(new CustomEvent("show-links",{detail:{device:this.deviceAddress,interfaceId:this.interfaceId,deviceName:this._device?.name||this.deviceAddress},bubbles:!0,composed:!0}))}_handleShowSchedules(){this.dispatchEvent(new CustomEvent("show-schedules",{detail:{device:this.deviceAddress,interfaceId:this.interfaceId,deviceName:this._device?.name||this.deviceAddress},bubbles:!0,composed:!0}))}async _handleExport(e){try{const t=await async function(e,t,i,s,a="MASTER"){return e.callWS({type:"homematicip_local/config/export_paramset",entry_id:t,interface_id:i,channel_address:s,paramset_key:a})}(this.hass,this.entryId,this.interfaceId,e.address,"MASTER"),i=new Blob([t.json_data],{type:"application/json"}),s=URL.createObjectURL(i),a=document.createElement("a");a.href=s,a.download=`${e.address.replace(/:/g,"_")}_MASTER.json`,a.click(),URL.revokeObjectURL(s),qt(this,{message:this._l("device_detail.export_success")})}catch{qt(this,{message:this._l("device_detail.export_failed")})}}async _handleImport(e){const t=document.createElement("input");t.type="file",t.accept=".json",t.onchange=async()=>{const i=t.files?.[0];if(i)try{const t=await Mt(i),s=function(e){const{values:t}=JSON.parse(e);if("object"!=typeof t||null===t||Array.isArray(t))throw new Error("The file holds no channel configuration");return Object.entries(t)}(t);if(!await Zt(0,{title:this._l("device_detail.import_confirm_title"),text:[this._l("device_detail.import_confirm_text",{channel:e.address,count:s.length}),s.map(([e,t])=>`${e}: ${JSON.stringify(t)}`).join("\n")].join("\n\n"),confirmText:this._l("device_detail.import"),dismissText:this._l("common.cancel")}))return;const a=await async function(e,t,i,s,a,r="MASTER"){return e.callWS({type:"homematicip_local/config/import_paramset",entry_id:t,interface_id:i,channel_address:s,json_data:a,paramset_key:r})}(this.hass,this.entryId,this.interfaceId,e.address,t,"MASTER");qt(this,a.success?{message:this._l("device_detail.import_success")}:{message:this._l("device_detail.import_validation_failed")})}catch(e){qt(this,{message:this._l(e instanceof Tt?"common.file_too_large":"device_detail.import_failed")})}},t.click()}async _copyToClipboard(e){try{await navigator.clipboard.writeText(e),qt(this,{message:this._l("device_detail.copied")})}catch{qt(this,{message:this._l("device_detail.copy_failed")})}}_isVirtualChannel(e){return parseInt(e.address.split(":").pop()??"0")>=50}_isWeekProgramChannel(e){return e.channel_type.endsWith("WEEK_PROFILE")}_handleIconError(e){e.target.style.display="none"}render(){if(this._loading)return O`<div class="loading">${this._l("common.loading")}</div>`;if(this._error)return O`<div class="error">
        ${this._error}
        <br />
        <ha-button outlined @click=${this._fetchDevice}> ${this._l("common.retry")} </ha-button>
      </div>`;if(!this._device)return O`<div class="empty-state">${this._l("device_detail.not_found")}</div>`;const e=this._device,t=e.channels.find(e=>!e.address.includes(":")),i=e.channels.find(e=>e.address.endsWith(":0")),s=e.channels.filter(e=>e.address.includes(":")&&!e.address.endsWith(":0")).sort((e,t)=>parseInt(e.address.split(":").pop()??"0",10)-parseInt(t.address.split(":").pop()??"0",10));return O`
      <ha-icon-button
        class="back-button"
        .path=${"M20,11V13H8L13.5,18.5L12.08,19.92L4.16,12L12.08,4.08L13.5,5.5L8,11H20Z"}
        @click=${this._handleBack}
        .label=${this._l("common.back")}
      ></ha-icon-button>

      <div class="device-header">
        ${e.device_icon?O`<img
              class="device-icon"
              src=${De(this.entryId,e.device_icon)}
              alt=""
              @error=${this._handleIconError}
            />`:j}
        <div class="device-header-text">
          <h2>${e.model} — ${e.name}</h2>
          <div class="device-info">
            ${this._l("device_detail.address")}: ${e.address}
            <ha-icon-button
              class="copy-btn"
              .path=${"M19,21H8V7H19M19,5H8A2,2 0 0,0 6,7V21A2,2 0 0,0 8,23H19A2,2 0 0,0 21,21V7A2,2 0 0,0 19,5M16,1H4A2,2 0 0,0 2,3V17H4V3H16V1Z"}
              @click=${()=>this._copyToClipboard(e.address)}
              .label=${this._l("device_detail.copy")}
            ></ha-icon-button>
            | ${this._l("device_detail.firmware")}: ${e.firmware}
            <ha-icon-button
              class="copy-btn"
              .path=${"M19,21H8V7H19M19,5H8A2,2 0 0,0 6,7V21A2,2 0 0,0 8,23H19A2,2 0 0,0 21,21V7A2,2 0 0,0 19,5M16,1H4A2,2 0 0,0 2,3V17H4V3H16V1Z"}
              @click=${()=>this._copyToClipboard(e.firmware)}
              .label=${this._l("device_detail.copy")}
            ></ha-icon-button>
          </div>
        </div>
        <div class="header-actions">
          ${Ae.has(e.interface)?O`
                <ha-button outlined @click=${this._handleShowLinks}>
                  ${this._l("device_detail.show_links")}
                </ha-button>
              `:j}
          ${this._hasSchedule?O`
                <ha-button outlined @click=${this._handleShowSchedules}>
                  ${this._l("device_detail.show_schedules")}
                </ha-button>
              `:j}
          <ha-button outlined @click=${this._handleShowHistory}>
            ${this._l("device_detail.show_history")}
          </ha-button>
        </div>
      </div>

      ${t?this._renderDeviceChannel(t):j}
      ${i?this._renderMaintenanceChannel(i,e.maintenance):j}
      ${s.map(e=>this._renderChannel(e))}
    `}_renderImportButton(e){return this.editable?O`
      <ha-icon-button
        data-action="import"
        .path=${"M9,16V10H5L12,3L19,10H15V16H9M5,20V18H19V20H5Z"}
        @click=${()=>this._handleImport(e)}
        .label=${this._l("device_detail.import")}
      ></ha-icon-button>
    `:j}_renderDeviceChannel(e){return e.paramset_keys.includes("MASTER")?O`
      <div class="channel-card device-channel">
        <div class="channel-header">
          ${this._l("device_detail.device_config")}: ${e.channel_type_label}
        </div>
        <div class="channel-actions">
          <ha-button outlined @click=${()=>this._handleChannelClick(e)}>
            <ha-icon slot="icon" .icon=${"mdi:cog"}></ha-icon>
            ${this._l("device_detail.configure_master")}
          </ha-button>
          <ha-icon-button
            .path=${"M5,20H19V18H5M19,9H15V3H9V9H5L12,16L19,9Z"}
            @click=${()=>this._handleExport(e)}
            .label=${this._l("device_detail.export")}
          ></ha-icon-button>
          ${this._renderImportButton(e)}
        </div>
      </div>
    `:j}_renderMaintenanceChannel(e,t){const i=t&&Object.keys(t).length>0,s=e.paramset_keys.includes("MASTER");return i||s?O`
      <div class="channel-card maintenance">
        <div class="channel-header">
          ${this._l("device_detail.channel")} 0: ${e.channel_type_label}
        </div>
        ${i?this._renderStatusSummary(t):j}
        ${s?O`
              <div class="channel-actions">
                <ha-button outlined @click=${()=>this._handleChannelClick(e)}>
                  <ha-icon slot="icon" .icon=${"mdi:cog"}></ha-icon>
                  ${this._l("device_detail.configure_master")}
                </ha-button>
                <ha-icon-button
                  .path=${"M5,20H19V18H5M19,9H15V3H9V9H5L12,16L19,9Z"}
                  @click=${()=>this._handleExport(e)}
                  .label=${this._l("device_detail.export")}
                ></ha-icon-button>
                ${this._renderImportButton(e)}
              </div>
            `:j}
      </div>
    `:j}_renderStatusSummary(e){const t=[];return void 0!==e.rssi_device&&t.push({label:this._l("device_detail.rssi_device"),value:`${e.rssi_device} dBm`,icon:"mdi:signal"}),t.push({label:this._l("device_detail.rssi_peer"),value:null!=e.rssi_peer?`${e.rssi_peer} dBm`:"—",icon:"mdi:signal"}),void 0!==e.dutycycle&&t.push({label:this._l("device_detail.dutycycle"),value:this._l(e.dutycycle?"device_detail.yes":"device_detail.no"),icon:"mdi:timer-outline"}),void 0!==e.low_bat&&t.push({label:this._l("device_detail.low_bat"),value:this._l(e.low_bat?"device_detail.yes":"device_detail.no"),icon:"mdi:battery-alert"}),void 0!==e.unreach&&t.push({label:this._l("device_detail.unreach"),value:this._l(e.unreach?"device_detail.no":"device_detail.yes"),icon:e.unreach?"mdi:close-circle":"mdi:check-circle"}),void 0!==e.config_pending&&t.push({label:this._l("device_detail.config_pending_label"),value:this._l(e.config_pending?"device_detail.yes":"device_detail.no"),icon:"mdi:information-outline"}),0===t.length?j:O`
      <div class="status-grid">
        ${t.map(e=>O`
            <div class="status-item">
              <ha-icon class="status-icon" .icon=${e.icon}></ha-icon>
              <span>${e.label}: ${e.value}</span>
            </div>
          `)}
      </div>
    `}_renderChannel(e){const t=e.address.split(":").pop()??"",i=e.paramset_keys.includes("MASTER"),s=this._isVirtualChannel(e);return this._isWeekProgramChannel(e)&&this._hasSchedule?this._renderWeekProgramChannel(e,t,s):O`
      <div class="channel-card ${s?"virtual":""}">
        <div class="channel-header">
          ${this._l("device_detail.channel")} ${t}: ${e.channel_type_label}
          ${s?O`<span class="virtual-badge">${this._l("device_detail.virtual")}</span>`:j}
        </div>
        ${i?O`
              <div class="channel-actions">
                <ha-button outlined @click=${()=>this._handleChannelClick(e)}>
                  <ha-icon slot="icon" .icon=${"mdi:cog"}></ha-icon>
                  ${this._l("device_detail.configure_master")}
                </ha-button>
                <ha-icon-button
                  .path=${"M5,20H19V18H5M19,9H15V3H9V9H5L12,16L19,9Z"}
                  @click=${()=>this._handleExport(e)}
                  .label=${this._l("device_detail.export")}
                ></ha-icon-button>
                ${this._renderImportButton(e)}
              </div>
            `:O`
              <div class="channel-no-config">${this._l("device_detail.no_master_config")}</div>
            `}
      </div>
    `}_renderWeekProgramChannel(e,t,i){return O`
      <div class="channel-card week-program ${i?"virtual":""}">
        <div class="channel-header">
          ${this._l("device_detail.channel")} ${t}: ${e.channel_type_label}
          ${i?O`<span class="virtual-badge">${this._l("device_detail.virtual")}</span>`:j}
        </div>
        <div class="channel-actions">
          <ha-button outlined @click=${this._handleShowSchedules}>
            <ha-icon slot="icon" .icon=${"mdi:calendar-clock"}></ha-icon>
            ${this._l("device_detail.edit_schedule")}
          </ha-button>
          <span class="schedule-hint">${this._l("device_detail.schedule_channel_hint")}</span>
        </div>
      </div>
    `}static{this.styles=[Se,n`
      .back-button {
        margin-bottom: 8px;
      }

      .device-header {
        display: flex;
        align-items: flex-start;
        gap: 16px;
        margin-bottom: 16px;
        flex-wrap: wrap;
      }

      .device-icon {
        height: 48px;
        width: 48px;
        object-fit: contain;
        flex-shrink: 0;
      }

      :host(.dark-theme) .device-icon {
        filter: invert(1) hue-rotate(180deg);
      }

      .device-header-text {
        flex: 1;
        min-width: 0;
      }

      .device-header-text h2 {
        margin: 8px 0 4px;
        font-size: 20px;
        font-weight: 400;
      }

      .header-actions {
        display: flex;
        gap: 8px;
        margin-top: 8px;
        flex-wrap: wrap;
      }

      .channel-card {
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 8px;
        margin-bottom: 12px;
        overflow: hidden;
      }

      .channel-card.device-channel {
        border-color: var(--primary-color, #03a9f4);
      }

      .channel-card.maintenance {
        border-color: var(--primary-color, #03a9f4);
      }

      .channel-header {
        font-size: 14px;
        font-weight: 500;
        padding: 12px 16px;
        background: var(--secondary-background-color, #fafafa);
        border-bottom: 1px solid var(--divider-color, #e0e0e0);
      }

      .channel-actions {
        padding: 8px 16px;
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
        align-items: center;
      }

      .channel-no-config {
        padding: 8px 16px;
        color: var(--secondary-text-color);
        font-size: 13px;
      }

      .status-icon {
        --ha-icon-display-size: 20px;
        color: var(--secondary-text-color);
      }

      .copy-btn {
        --ha-icon-button-size: 28px;
        --ha-icon-button-icon-size: 16px;
        color: var(--secondary-text-color);
        vertical-align: middle;
      }

      .channel-card.week-program {
        border-color: var(--secondary-text-color, #888);
        opacity: 0.8;
      }

      .schedule-hint {
        color: var(--secondary-text-color);
        font-size: 13px;
        font-style: italic;
      }

      .channel-card.virtual {
        border-style: dashed;
      }

      .virtual-badge {
        display: inline-block;
        font-size: 11px;
        padding: 1px 8px;
        border-radius: 12px;
        background: var(--secondary-text-color, #888);
        color: #fff;
        margin-left: 8px;
        vertical-align: middle;
        font-weight: 400;
      }
    `]}};e([he({attribute:!1})],Qt.prototype,"hass",void 0),e([he()],Qt.prototype,"entryId",void 0),e([he()],Qt.prototype,"interfaceId",void 0),e([he()],Qt.prototype,"deviceAddress",void 0),e([he({type:Boolean})],Qt.prototype,"editable",void 0),e([_e()],Qt.prototype,"_device",void 0),e([_e()],Qt.prototype,"_hasSchedule",void 0),e([_e()],Qt.prototype,"_loading",void 0),e([_e()],Qt.prototype,"_error",void 0),Qt=e([we("hm-device-detail")],Qt);const Xt=new Set;class Jt{constructor(e,t){this._armed=!1,this._handleClick=async e=>{const t=e.composedPath()[0];(function(e,t=!0){if(e.defaultPrevented||0!==e.button||e.metaKey||e.ctrlKey||e.shiftKey)return;const i=e.composedPath().find(e=>"A"===e.tagName);if(!i||i.target||i.hasAttribute("download")||"external"===i.getAttribute("rel"))return;if("#"===i.getAttribute("href"))return;let s=i.href;if(!s||s.includes("mailto:"))return;const a=window.location.origin;return s.startsWith(a)?(s=s.slice(a.length),t&&e.preventDefault(),s):void 0})(e)&&await this._options.promptDiscard()&&(this._disarm(),t&&t.dispatchEvent(new MouseEvent(e.type,e)))},this._handleUnload=e=>{e.preventDefault()},this._host=e,this._options=t,e.addController(this)}hostUpdate(){this._options.isDirty()?this._arm():this._disarm()}hostDisconnected(){this._disarm()}confirmLeave(){return this._options.isDirty()?this._options.promptDiscard():Promise.resolve(!0)}_arm(){this._armed||(Xt.add(this),window.addEventListener("click",this._handleClick,!0),window.addEventListener("beforeunload",this._handleUnload),this._armed=!0)}_disarm(){this._armed&&(Xt.delete(this),window.removeEventListener("click",this._handleClick,!0),window.removeEventListener("beforeunload",this._handleUnload),this._armed=!1)}}let ei=class extends oe{constructor(){super(...arguments),this.presets=[],this.allowCustom=!1,this.value=null,this.parameterId="",this._isCustom=!1}firstUpdated(){this._isCustom=!this._isPresetValue(this.value)}render(){const e=this._isCustom?"__custom__":String(this.value??""),t=[...this.presets.map(e=>({value:String(e.value),label:e.label})),...this.allowCustom?[{value:"__custom__",label:"Custom..."}]:[]];return O`
      <div class="preset-select">
        <ha-select
          .value=${e}
          .options=${t}
          @selected=${this._handlePresetSelected}
          @closed=${e=>e.stopPropagation()}
        ></ha-select>
        ${this._isCustom?O`
              <input
                type="number"
                class="custom-input"
                .value=${String(this.value??"")}
                @change=${this._handleCustomChange}
              />
            `:j}
      </div>
    `}_isPresetValue(e){return null!=e&&this.presets.some(t=>t.value===e)}_handlePresetSelected(e){e.stopPropagation();const t=e.detail.value;if(!t)return;if("__custom__"===t)return void(this._isCustom=!0);this._isCustom=!1;const i=parseFloat(t);this._dispatchChange(isNaN(i)?t:i)}_handleCustomChange(e){const t=e.target,i=parseFloat(t.value);this._dispatchChange(isNaN(i)?t.value:i)}_dispatchChange(e){this.dispatchEvent(new CustomEvent("value-changed",{detail:{parameterId:this.parameterId,value:e,currentValue:this.value},bubbles:!0,composed:!0}))}static{this.styles=n`
    .preset-select {
      display: flex;
      gap: 8px;
      align-items: center;
    }
    ha-select {
      min-width: 150px;
    }
    .custom-input {
      width: 80px;
      padding: 8px;
      border: 1px solid var(--divider-color, #e0e0e0);
      border-radius: 4px;
      font-size: 14px;
    }
  `}};function ti(e,t){return e.option_labels?.[t]??t}function ii(e,t,i){return t.options&&"number"==typeof i&&i>=0&&i<t.options.length?ti(t,t.options[i]):"toggle"===t.widget?Bt(e,i?"form_parameter.toggle_on":"form_parameter.toggle_off"):String(i??"")}e([he({attribute:!1})],ei.prototype,"hass",void 0),e([he({attribute:!1})],ei.prototype,"presets",void 0),e([he({type:Boolean})],ei.prototype,"allowCustom",void 0),e([he()],ei.prototype,"value",void 0),e([he()],ei.prototype,"parameterId",void 0),e([_e()],ei.prototype,"_isCustom",void 0),ei=e([we("hm-form-preset-select")],ei);let si=class extends oe{constructor(){super(...arguments),this.value=null,this.modified=!1,this.validationError="",this.entryId="",this.interfaceId="",this.channelAddress="",this._helpExpanded=!1,this._detecting=!1}_getDisplayValue(e){return ii(this.hass,this.parameter,e)}_emitChange(e){this.dispatchEvent(new CustomEvent("value-changed",{detail:{parameterId:this.parameter.id,value:e,currentValue:this.parameter.current_value},bubbles:!0,composed:!0}))}get _supportsAutoDetect(){return Boolean(this.parameter.operations&&8&this.parameter.operations)}async _handleAutoDetect(){if(!this._detecting&&this.entryId&&this.interfaceId&&this.channelAddress){this._detecting=!0;try{const e=await async function(e,t,i,s,a){return e.callWS({type:"homematicip_local/config/determine_parameter",entry_id:t,interface_id:i,channel_address:s,parameter_id:a})}(this.hass,this.entryId,this.interfaceId,this.channelAddress,this.parameter.id);e.success?this._emitChange(e.value):qt(this,{message:Bt(this.hass,"form_parameter.detect_failed")})}catch{qt(this,{message:Bt(this.hass,"form_parameter.detect_failed")})}finally{this._detecting=!1}}}_renderAutoDetectButton(){return this._supportsAutoDetect?this._detecting?O`<ha-circular-progress indeterminate size="small"></ha-circular-progress>`:O`
      <ha-icon-button
        class="auto-detect-icon"
        .path=${"M7.5,5.6L5,7L6.4,4.5L5,2L7.5,3.4L10,2L8.6,4.5L10,7L7.5,5.6M19.5,15.4L22,14L20.6,16.5L22,19L19.5,17.6L17,19L18.4,16.5L17,14L19.5,15.4M22,2L20.6,4.5L22,7L19.5,5.6L17,7L18.4,4.5L17,2L19.5,3.4L22,2M13.34,12.78L15.78,10.34L13.66,8.22L11.22,10.66L13.34,12.78M14.37,7.29L16.71,9.63C17.1,10 17.1,10.65 16.71,11.04L5.04,22.71C4.65,23.1 4,23.1 3.63,22.71L1.29,20.37C0.9,20 0.9,19.35 1.29,18.96L12.96,7.29C13.35,6.9 14,6.9 14.37,7.29Z"}
        @click=${this._handleAutoDetect}
        .label=${Bt(this.hass,"form_parameter.auto_detect")}
      ></ha-icon-button>
    `:j}render(){const e=this.parameter,t=!e.writable;return O`
      <div class="parameter-row ${t?"read-only":""}">
        <div class="parameter-label">
          ${e.label}
          ${e.unit?O`<span class="parameter-unit">(${e.unit})</span>`:j}
          ${e.description?O`<ha-icon-button
                class="help-icon"
                .path=${"M11,18H13V16H11V18M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2M12,20C7.59,20 4,16.41 4,12C4,7.59 7.59,4 12,4C16.41,4 20,7.59 20,12C20,16.41 16.41,20 12,20M12,6A4,4 0 0,0 8,10H10A2,2 0 0,1 12,8A2,2 0 0,1 14,10C14,12 11,11.75 11,14H13C13,12.5 16,12.25 16,10A4,4 0 0,0 12,6Z"}
                @click=${()=>{this._helpExpanded=!this._helpExpanded}}
                .label=${"Info"}
              ></ha-icon-button>`:j}
          ${this.modified?O`<span class="modified-dot"></span>`:j}
        </div>
        <div class="parameter-control">
          ${this._renderWidget(e,t)}${this._renderAutoDetectButton()}
        </div>
      </div>
      ${this._helpExpanded&&e.description?O`<ha-markdown
            .content=${e.description}
            class="parameter-description"
          ></ha-markdown>`:j}
      ${this._renderRangeHint(e)}
      ${this.validationError?O`<ha-alert alert-type="error" id="error-${this.parameter.id}">
            ${this.validationError}
          </ha-alert>`:j}
    `}_renderRangeHint(e){if("toggle"===e.widget||"dropdown"===e.widget||"radio_group"===e.widget||"button"===e.widget||"read_only"===e.widget)return j;if(null==e.min&&null==e.max)return j;const t=[];return null!=e.min&&t.push(`Min: ${e.min}`),null!=e.max&&t.push(`Max: ${e.max}`),O`<div class="range-hint">${t.join(" · ")}</div>`}_renderWidget(e,t){if(e.presets&&e.presets.length>0&&!t)return O`
        <hm-form-preset-select
          .hass=${this.hass}
          .presets=${e.presets}
          .allowCustom=${e.allow_custom_value??!1}
          .value=${this.value}
          .parameterId=${e.id}
          @value-changed=${e=>{e.stopPropagation(),this._emitChange(e.detail.value)}}
        ></hm-form-preset-select>
      `;switch(e.widget){case"toggle":return O`
          <ha-switch
            .checked=${Boolean(this.value)}
            .disabled=${t}
            @change=${e=>{this._emitChange(e.target.checked)}}
          ></ha-switch>
        `;case"slider_with_input":return O`
          <div class="slider-group">
            <ha-slider
              .min=${e.min??0}
              .max=${e.max??100}
              .step=${e.step??1}
              .value=${Number(this.value??e.min??0)}
              .disabled=${t}
              @change=${t=>{const i=Number(t.target.value),s="integer"===e.type?Math.round(i):i;s!==this.value&&this._emitChange(s)}}
            ></ha-slider>
            <input
              type="number"
              class="number-input"
              .min=${String(e.min??"")}
              .max=${String(e.max??"")}
              .step=${String(e.step??1)}
              .value=${String(this.value??"")}
              ?disabled=${t}
              @change=${t=>{const i=Number(t.target.value);this._emitChange("integer"===e.type?Math.round(i):i)}}
            />
          </div>
        `;case"number_input":return O`
          <input
            type="number"
            class="number-input"
            .min=${String(e.min??"")}
            .max=${String(e.max??"")}
            .step=${String(e.step??1)}
            .value=${String(this.value??"")}
            ?disabled=${t}
            @change=${t=>{const i=Number(t.target.value);this._emitChange("integer"===e.type?Math.round(i):i)}}
          />
        `;case"dropdown":return O`
          <ha-select
            .value=${String(this.value??0)}
            .disabled=${t}
            .options=${(e.options??[]).map((t,i)=>({value:String(i),label:ti(e,t)}))}
            @selected=${e=>{e.stopPropagation();const t=parseInt(e.detail.value,10);Number.isNaN(t)||t===this.value||this._emitChange(t)}}
            @closed=${e=>e.stopPropagation()}
          ></ha-select>
        `;case"radio_group":return O`
          <ha-radio-group
            .value=${String(this.value??"")}
            .disabled=${t}
            @value-changed=${e=>{const t=parseInt(e.detail.value,10);Number.isNaN(t)||t===this.value||this._emitChange(t)}}
          >
            ${(e.options??[]).map((t,i)=>O`
                <ha-radio-option .value=${String(i)}>
                  ${ti(e,t)}
                </ha-radio-option>
              `)}
          </ha-radio-group>
        `;case"text_input":return O`
          <input
            type="text"
            .value=${String(this.value??"")}
            ?disabled=${t}
            @change=${e=>{this._emitChange(e.target.value)}}
          />
        `;case"button":return O`
          <ha-button outlined .disabled=${t} @click=${()=>this._emitChange(!0)}>
            ${e.label}
          </ha-button>
        `;default:return O`<span class="read-only-value">${this._getDisplayValue(this.value)}</span>`}}static{this.styles=[Se,n`
      .read-only {
        opacity: 0.7;
      }

      .help-icon {
        --ha-icon-button-size: 28px;
        --ha-icon-button-icon-size: 16px;
        color: var(--secondary-text-color);
        opacity: 0.6;
        margin: -4px 0;
      }

      .help-icon:hover {
        opacity: 1;
        color: var(--primary-color, #03a9f4);
      }

      .auto-detect-icon {
        --ha-icon-button-size: 28px;
        --ha-icon-button-icon-size: 16px;
        color: var(--secondary-text-color);
        opacity: 0.7;
        margin: -4px 0;
        flex-shrink: 0;
      }

      .auto-detect-icon:hover {
        opacity: 1;
        color: var(--primary-color, #03a9f4);
      }

      .slider-group {
        display: flex;
        align-items: center;
        gap: 8px;
      }

      .slider-group ha-slider {
        flex: 1;
        min-width: 80px;
      }

      .number-input {
        width: 80px;
        padding: 4px 8px;
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 4px;
        font-size: 14px;
        background: var(--card-background-color, #fff);
        color: var(--primary-text-color);
      }

      ha-select {
        min-width: 120px;
      }

      input[type="text"] {
        padding: 6px 8px;
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 4px;
        font-size: 14px;
        background: var(--card-background-color, #fff);
        color: var(--primary-text-color);
        min-width: 120px;
      }

      ha-radio-group {
        display: flex;
        flex-direction: column;
        gap: 4px;
      }

      .read-only-value {
        font-size: 14px;
        color: var(--secondary-text-color);
      }

      .range-hint {
        font-size: 11px;
        color: var(--secondary-text-color);
        margin: 2px 0 4px;
        opacity: 0.8;
      }

      .parameter-description {
        display: block;
        font-size: 12px;
        color: var(--secondary-text-color);
        margin: 0 0 4px;
        padding: 8px 12px;
        background: var(--secondary-background-color, #fafafa);
        border-radius: 4px;
        line-height: 1.4;
        animation: fadeIn 0.15s ease-out;
      }

      @keyframes fadeIn {
        from {
          opacity: 0;
        }
        to {
          opacity: 1;
        }
      }

      @media (max-width: 600px) {
        .slider-group {
          width: 100%;
        }

        .number-input {
          width: 100%;
          box-sizing: border-box;
          font-size: 16px;
          min-height: 44px;
        }

        ha-select {
          width: 100%;
          box-sizing: border-box;
        }

        input[type="text"] {
          width: 100%;
          box-sizing: border-box;
          font-size: 16px;
          min-height: 44px;
        }

        ha-radio-option {
          min-height: 44px;
        }
      }
    `]}};e([he({attribute:!1})],si.prototype,"hass",void 0),e([he({attribute:!1})],si.prototype,"parameter",void 0),e([he()],si.prototype,"value",void 0),e([he({type:Boolean})],si.prototype,"modified",void 0),e([he()],si.prototype,"validationError",void 0),e([he()],si.prototype,"entryId",void 0),e([he()],si.prototype,"interfaceId",void 0),e([he()],si.prototype,"channelAddress",void 0),e([_e()],si.prototype,"_helpExpanded",void 0),e([_e()],si.prototype,"_detecting",void 0),si=e([we("hm-form-parameter")],si);let ai=class extends oe{render(){const e=this.subsetGroup,t=e.current_option_id,i=e.options.map(e=>({value:String(e.id),label:e.label}));return O`
      <div class="subset-select">
        <div class="subset-label">${e.label}</div>
        <ha-select
          .value=${null!=t?String(t):""}
          .options=${i}
          @selected=${this._handleSelected}
          @closed=${e=>e.stopPropagation()}
        ></ha-select>
      </div>
    `}_handleSelected(e){e.stopPropagation();const t=e.detail.value;if(!t)return;const i=parseInt(t,10),s=this.subsetGroup.options.find(e=>e.id===i);if(s)for(const[e,t]of Object.entries(s.values))this.dispatchEvent(new CustomEvent("value-changed",{detail:{parameterId:e,value:t},bubbles:!0,composed:!0}))}static{this.styles=n`
    .subset-select {
      margin: 8px 0;
    }
    .subset-label {
      font-weight: 500;
      margin-bottom: 4px;
      color: var(--primary-text-color);
    }
    ha-select {
      min-width: 200px;
    }
  `}};e([he({attribute:!1})],ai.prototype,"hass",void 0),e([he({attribute:!1})],ai.prototype,"subsetGroup",void 0),ai=e([we("hm-form-subset-select")],ai);const ri=[{unit:0,value:0,label_en:"Not active",label_de:"Nicht aktiv"},{unit:0,value:1,label_en:"100ms",label_de:"100ms"},{unit:0,value:3,label_en:"300ms",label_de:"300ms"},{unit:0,value:5,label_en:"500ms",label_de:"500ms"},{unit:0,value:15,label_en:"1500ms",label_de:"1500ms"},{unit:1,value:1,label_en:"1 second",label_de:"1 Sekunde"},{unit:1,value:2,label_en:"2 seconds",label_de:"2 Sekunden"},{unit:1,value:3,label_en:"3 seconds",label_de:"3 Sekunden"},{unit:1,value:30,label_en:"30 seconds",label_de:"30 Sekunden"},{unit:2,value:1,label_en:"1 minute",label_de:"1 Minute"},{unit:2,value:2,label_en:"2 minutes",label_de:"2 Minuten"},{unit:2,value:4,label_en:"4 minutes",label_de:"4 Minuten"},{unit:2,value:15,label_en:"15 minutes",label_de:"15 Minuten"}];let ni=class extends oe{constructor(){super(...arguments),this.pendingChanges=new Map,this.validationErrors={},this.expertMode=!1,this.entryId="",this.interfaceId="",this.channelAddress="",this._customModePairs=new Set}_isDstParam(e){return e.startsWith("DST_START_")||e.startsWith("DST_END_")}_detectDstGroups(e){const t=[],i=[],s=new Set;for(const a of e.parameters)a.id.startsWith("DST_START_")?(t.push(a),s.add(a.id)):a.id.startsWith("DST_END_")&&(i.push(a),s.add(a.id));return{startParams:t,endParams:i,dstIds:s}}_formatMinutesAsTime(e){const t=Math.floor(e/60),i=e%60;return`${String(t).padStart(2,"0")}:${String(i).padStart(2,"0")}`}_renderDstGroup(e,t){return O`
      <div class="dst-group">
        <div class="dst-group-header">${e}</div>
        ${t.map(e=>{const t=this._getEffectiveValue(e);if(e.id.endsWith("_TIME")){const i=Number(t??0);return O`
              <div class="parameter-row">
                <div class="parameter-label">
                  ${e.label}
                  ${this._isModified(e)?O`<span class="modified-dot"></span>`:j}
                </div>
                <div class="parameter-control">
                  <input
                    type="time"
                    .value=${this._formatMinutesAsTime(i)}
                    ?disabled=${!e.writable}
                    @change=${t=>{const i=t.target,[s,a]=i.value.split(":").map(Number);this._dispatchValueChanged(e.id,60*s+a,e.current_value)}}
                  />
                </div>
              </div>
            `}return O`
            <hm-form-parameter
              .hass=${this.hass}
              .parameter=${e}
              .value=${t}
              .modified=${this._isModified(e)}
              .validationError=${this.validationErrors[e.id]??""}
              .entryId=${this.entryId}
              .interfaceId=${this.interfaceId}
              .channelAddress=${this.channelAddress}
              @value-changed=${this._handleValueChanged}
            ></hm-form-parameter>
          `})}
      </div>
    `}_getEffectiveValue(e){return this.pendingChanges.has(e.id)?this.pendingChanges.get(e.id):e.current_value}_isModified(e){return this.pendingChanges.has(e.id)}_detectPairs(e){const t=new Map,i=new Set;for(const s of e.parameters){if(s.id.endsWith("_UNIT")){const a=s.id.slice(0,-5),r=e.parameters.find(e=>e.id===`${a}_VALUE`);r&&(t.set(a,{unitParam:s,valueParam:r}),i.add(s.id),i.add(r.id))}if(s.id.endsWith("_TIME_BASE")){const a=s.id.slice(0,-10),r=e.parameters.find(e=>e.id===`${a}_TIME_FACTOR`);r&&(t.set(`${a}_TIME`,{unitParam:s,valueParam:r}),i.add(s.id),i.add(r.id))}}return{pairs:t,pairedIds:i}}_derivePairLabel(e,t){if("de"===t){if(e.startsWith("Wert "))return e.slice(5)}else if(e.endsWith(" Value"))return e.slice(0,-6);return e}render(){if(!this.schema||!this.schema.sections)return j;const e=new Set,t=this.schema.subset_groups??[];for(const i of t)for(const t of i.member_params)e.add(t);const i=new Set;return O`
      ${this.schema.sections.map(s=>{const{pairs:a,pairedIds:r}=this._detectPairs(s),{startParams:n,endParams:o,dstIds:l}=this._detectDstGroups(s),d=new Set;return O`
          <div class="form-section">
            <div class="section-header">${s.title}</div>
            ${s.parameters.map(s=>{if(d.has(s.id))return j;if(s.hidden_by_default&&!this.expertMode)return j;if(l.has(s.id)&&l.size>0){for(const e of l)d.add(e);return O`
                  ${n.length?this._renderDstGroup(Bt(this.hass,"config_form.dst_start"),n):j}
                  ${o.length?this._renderDstGroup(Bt(this.hass,"config_form.dst_end"),o):j}
                `}if(e.has(s.id)){const e=t.find(e=>e.member_params.includes(s.id));return e&&!i.has(e.id)?(i.add(e.id),O`
                    <hm-form-subset-select
                      .hass=${this.hass}
                      .subsetGroup=${e}
                      @value-changed=${this._handleValueChanged}
                    ></hm-form-subset-select>
                  `):j}if(s.visible_when){const e=this._getEffectiveValue({id:s.visible_when.trigger_param,current_value:this._getCurrentParamValue(s.visible_when.trigger_param)})===s.visible_when.trigger_value;if(!(s.visible_when.invert?!e:e))return j}if(r.has(s.id)){const e=[...a.entries()].find(([,e])=>e.unitParam.id===s.id||e.valueParam.id===s.id);if(e)return d.add(e[1].unitParam.id),d.add(e[1].valueParam.id),this._renderTimePair(e[0],e[1])}return O`
                <hm-form-parameter
                  .hass=${this.hass}
                  .parameter=${s}
                  .value=${this._getEffectiveValue(s)}
                  .modified=${this._isModified(s)}
                  .validationError=${this.validationErrors[s.id]??""}
                  .entryId=${this.entryId}
                  .interfaceId=${this.interfaceId}
                  .channelAddress=${this.channelAddress}
                  @value-changed=${this._handleValueChanged}
                ></hm-form-parameter>
              `})}
          </div>
        `})}
    `}_getCurrentParamValue(e){if(this.pendingChanges.has(e))return this.pendingChanges.get(e);for(const t of this.schema?.sections??[]){const i=t.parameters.find(t=>t.id===e);if(i)return i.current_value}}_renderTimePair(e,t){const{unitParam:i,valueParam:s}=t,a=this.hass.config.language??"en",r=Number(this._getEffectiveValue(i)??0),n=Number(this._getEffectiveValue(s)??0),o=this._isModified(i)||this._isModified(s),l=!i.writable||!s.writable,d=this._derivePairLabel(s.label,a),c=ri.findIndex(e=>e.unit===r&&e.value===n),h=this._customModePairs.has(e)||c<0,_=h?"custom":String(c);return O`
      <div class="parameter-row ${l?"read-only":""}">
        <div class="parameter-label">
          ${d} ${o?O`<span class="modified-dot"></span>`:j}
        </div>
        <div class="parameter-control">
          <ha-select
            .value=${_}
            .disabled=${l}
            .options=${[...ri.map((e,t)=>({value:String(t),label:"de"===a?e.label_de:e.label_en})),{value:"custom",label:Bt(this.hass,"form_parameter.custom_value")}]}
            @selected=${t=>this._handlePresetSelected(t,e,i,s)}
            @closed=${e=>e.stopPropagation()}
          ></ha-select>
        </div>
      </div>
      ${this._renderPairValidationErrors(i,s)}
      ${h?this._renderCustomFields(i,s):j}
    `}_renderPairValidationErrors(e,t){const i=this.validationErrors[e.id],s=this.validationErrors[t.id];return i||s?O`
      ${i?O`<ha-alert alert-type="error">${i}</ha-alert>`:j}
      ${s?O`<ha-alert alert-type="error">${s}</ha-alert>`:j}
    `:j}_renderCustomFields(e,t){return O`
      <div class="custom-fields">
        <hm-form-parameter
          .hass=${this.hass}
          .parameter=${e}
          .value=${this._getEffectiveValue(e)}
          .modified=${this._isModified(e)}
          .validationError=${""}
          .entryId=${this.entryId}
          .interfaceId=${this.interfaceId}
          .channelAddress=${this.channelAddress}
          @value-changed=${this._handleValueChanged}
        ></hm-form-parameter>
        <hm-form-parameter
          .hass=${this.hass}
          .parameter=${t}
          .value=${this._getEffectiveValue(t)}
          .modified=${this._isModified(t)}
          .validationError=${""}
          .entryId=${this.entryId}
          .interfaceId=${this.interfaceId}
          .channelAddress=${this.channelAddress}
          @value-changed=${this._handleValueChanged}
        ></hm-form-parameter>
      </div>
    `}_handlePresetSelected(e,t,i,s){e.stopPropagation();const a=e.detail.value;if(!a||"custom"===a)return this._customModePairs.add(t),void this.requestUpdate();this._customModePairs.delete(t);const r=ri[parseInt(a,10)];if(r){const e=Number(this._getEffectiveValue(i)??0),t=Number(this._getEffectiveValue(s)??0);if(r.unit===e&&r.value===t)return;this._dispatchValueChanged(i.id,r.unit,i.current_value),this._dispatchValueChanged(s.id,r.value,s.current_value)}}_dispatchValueChanged(e,t,i){this.dispatchEvent(new CustomEvent("value-changed",{detail:{parameterId:e,value:t,currentValue:i},bubbles:!0,composed:!0}))}_handleValueChanged(e){this.dispatchEvent(new CustomEvent("value-changed",{detail:e.detail,bubbles:!0,composed:!0}))}static{this.styles=[Se,n`
      .form-section {
        margin-bottom: 16px;
      }

      .custom-fields {
        padding-left: 16px;
        border-left: 2px solid var(--divider-color, #e0e0e0);
        margin: 0 0 8px;
      }

      .dst-group {
        margin: 8px 0;
        padding-left: 16px;
        border-left: 2px solid var(--divider-color, #e0e0e0);
      }

      .dst-group-header {
        font-weight: 500;
        margin-bottom: 4px;
        color: var(--primary-text-color);
      }

      .dst-group input[type="time"] {
        padding: 4px 8px;
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 4px;
        font-size: 14px;
        background: var(--card-background-color, #fff);
        color: var(--primary-text-color);
      }

      @media (max-width: 600px) {
        .custom-fields,
        .dst-group {
          padding-left: 8px;
        }

        .dst-group input[type="time"] {
          font-size: 16px;
          min-height: 44px;
          width: 100%;
          box-sizing: border-box;
        }
      }
    `]}};e([he({attribute:!1})],ni.prototype,"hass",void 0),e([he({attribute:!1})],ni.prototype,"schema",void 0),e([he({attribute:!1})],ni.prototype,"pendingChanges",void 0),e([he({attribute:!1})],ni.prototype,"validationErrors",void 0),e([he({type:Boolean})],ni.prototype,"expertMode",void 0),e([he()],ni.prototype,"entryId",void 0),e([he()],ni.prototype,"interfaceId",void 0),e([he()],ni.prototype,"channelAddress",void 0),ni=e([we("hm-config-form")],ni);let oi=class extends oe{constructor(){super(...arguments),this.entryId="",this.interfaceId="",this.channelAddress="",this.channelType="",this.paramsetKey="MASTER",this.deviceName="",this.editable=!0,this._schema=null,this._pendingChanges=new Map,this._loading=!0,this._saving=!1,this._error="",this._validationErrors={},this._expertMode=!1,this._history=new ht(500),this._canUndo=!1,this._canRedo=!1,this._sessionActive=!1,this._sessionQueue=Promise.resolve(),this._sessionTask=0,this._unsavedGuard=new Jt(this,{isDirty:()=>this._isDirty,promptDiscard:()=>this._promptDiscard()})}updated(e){(e.has("channelAddress")||e.has("entryId"))&&this.entryId&&this.channelAddress&&this._fetchSchema(),e.has("hass")&&this.hass&&this.classList.toggle("dark-theme",this.hass.themes?.darkMode??!1)}async _fetchSchema(){this._loading=!0,this._error="",this._resetChanges(),this._sessionTask++,this._sessionActive=!1;try{this._schema=await Te(this.hass,this.entryId,this.interfaceId,this.channelAddress,this.channelType,this.paramsetKey),await Me(this.hass,this.entryId,this.interfaceId,this.channelAddress,this.paramsetKey),this._sessionActive=!0}catch(e){this._error=Ee(e)}finally{this._loading=!1}}_l(e,t){return Bt(this.hass,e,t)}get _isDirty(){return this._pendingChanges.size>0}get _target(){const{entryId:e,interfaceId:t,channelAddress:i,paramsetKey:s}=this;return{entryId:e,interfaceId:t,channelAddress:i,paramsetKey:s}}_resetChanges(){this._history.clear(),this._history.push(new Map),this._showChanges(new Map),this._validationErrors={}}_showChanges(e){this._pendingChanges=e,this._canUndo=this._history.canUndo,this._canRedo=this._history.canRedo}_applyChanges(e){this._history.push(e),this._showChanges(e)}_handleValueChanged(e){const{parameterId:t,value:i,currentValue:s}=e.detail;if(i===(this._pendingChanges.has(t)?this._pendingChanges.get(t):s))return;const a=new Map(this._pendingChanges);i===s?a.delete(t):a.set(t,i),this._applyChanges(a),this._validate([t,i])}async _replaySession(e,t){const{entryId:i,interfaceId:s,channelAddress:a,paramsetKey:r}=e;await Me(this.hass,i,s,a,r);let n={};for(const[e,s]of t)n=(await Pe(this.hass,i,a,e,s,r)).validation_errors;return n}_validate(e){const t=++this._sessionTask,i=this._target,s=this._pendingChanges;this._sessionQueue=this._sessionQueue.then(async()=>{let a;if(e&&this._sessionActive)try{a=(await Pe(this.hass,i.entryId,i.channelAddress,e[0],e[1],i.paramsetKey)).validation_errors}catch{}if(!a){if(t!==this._sessionTask)return void(this._sessionActive=!1);try{a=await this._replaySession(i,s),this._sessionActive=!0}catch{this._sessionActive=!1,a={}}}t===this._sessionTask&&(this._validationErrors=a)})}_handleUndo(){const e=this._history.undo();e&&(this._showChanges(e),this._validate())}_handleRedo(){const e=this._history.redo();e&&(this._showChanges(e),this._validate())}_handleDiscard(){this._resetChanges(),this._validate()}_handleResetDefaults(){if(!this._schema)return;const e=new Map;for(const t of this._schema.sections)for(const i of t.parameters)i.writable&&void 0!==i.default&&i.default!==i.current_value&&e.set(i.id,i.default);this._applyChanges(e),this._validate()}async _handleSave(){if(!this._isDirty||this._saving)return;const e=this._pendingChanges,t=this._target,i=[...e.entries()].map(([e,t])=>{const i=this._findParameter(e);return`${i?.label??e}: ${i?ii(this.hass,i,i.current_value):"?"} → ${i?ii(this.hass,i,t):String(t)}`}).join("\n");if(await Zt(0,{title:this._l("channel_config.confirm_save_title"),text:`${this._l("channel_config.confirm_save_text",{count:e.size})}\n\n${i}`,confirmText:this._l("common.save"),dismissText:this._l("common.cancel")})){this._saving=!0,this._validationErrors={};try{const i=await this._validateForSave(t,e);if(Object.keys(i).length>0)return this._validationErrors=i,void qt(this,{message:this._l("channel_config.validation_failed")});const s=await async function(e,t,i,s,a,r="MASTER",n=!0){return e.callWS({type:"homematicip_local/config/put_paramset",entry_id:t,interface_id:i,channel_address:s,paramset_key:r,values:a,validate:n})}(this.hass,t.entryId,t.interfaceId,t.channelAddress,Object.fromEntries(e),t.paramsetKey);s.success?(qt(this,{message:this._l("channel_config.save_success")}),await this._fetchSchema()):Object.keys(s.validation_errors).length>0?(this._validationErrors=s.validation_errors,qt(this,{message:this._l("channel_config.validation_failed")})):qt(this,{message:this._l("channel_config.save_failed")})}catch(e){this._error=Ee(e),qt(this,{message:this._l("channel_config.save_failed")})}finally{this._saving=!1}}}async _validateForSave(e,t){this._sessionTask++,await this._sessionQueue;try{const i=await this._replaySession(e,t);return this._sessionActive=!0,i}catch{return this._sessionActive=!1,{}}}_findParameter(e){if(this._schema)for(const t of this._schema.sections){const i=t.parameters.find(t=>t.id===e);if(i)return i}}async _promptDiscard(){return Zt(0,{title:this._l("channel_config.unsaved_title"),text:this._l("channel_config.unsaved_warning"),confirmText:this._l("channel_config.discard"),dismissText:this._l("common.cancel"),destructive:!0})}async _handleBack(){if(!this._isDirty||await this._promptDiscard()){if(this._sessionActive){try{await async function(e,t,i,s="MASTER"){return e.callWS({type:"homematicip_local/config/session_discard",entry_id:t,channel_address:i,paramset_key:s})}(this.hass,this.entryId,this.channelAddress,this.paramsetKey)}catch{}this._sessionActive=!1}this.dispatchEvent(new CustomEvent("back",{bubbles:!0,composed:!0}))}}_handleExpertModeToggle(e){this._expertMode=e.target.checked}_handleIconError(e){e.target.style.display="none"}render(){return this._loading?O`<div class="loading">${this._l("common.loading")}</div>`:this._error&&!this._schema?O`<div class="error">
        ${this._error}
        <br />
        <ha-button outlined @click=${this._fetchSchema}> ${this._l("common.retry")} </ha-button>
      </div>`:O`
      <ha-icon-button
        class="back-button"
        .path=${"M20,11V13H8L13.5,18.5L12.08,19.92L4.16,12L12.08,4.08L13.5,5.5L8,11H20Z"}
        @click=${this._handleBack}
        .label=${this._l("common.back")}
      ></ha-icon-button>

      <div class="config-header">
        ${this._schema?.device_icon?O`<img
                class="device-icon"
                src=${De(this.entryId,this._schema.device_icon)}
                alt=""
                @error=${this._handleIconError}
              />`:j}
        <div class="config-header-text">
          ${this.deviceName?O`<h2>${this.deviceName}</h2>`:j}
          <div class="device-info">
            ${this.channelAddress} —
            ${this._schema?.channel_type_label||this._schema?.channel_type||""} —
            ${this.paramsetKey}
          </div>
        </div>
      </div>

      <div class="expert-toggle">
        <label class="expert-label">
          <ha-switch
            .checked=${this._expertMode}
            @change=${this._handleExpertModeToggle}
          ></ha-switch>
          <span>${this._l("channel_config.expert_mode")}</span>
        </label>
        <span class="expert-hint">${this._l("channel_config.expert_mode_hint")}</span>
      </div>

      <div aria-live="polite">
        ${this._error?O`<div class="error">${this._error}</div>`:j}
      </div>
      ${this._schema?O`
              <hm-config-form
                .hass=${this.hass}
                .schema=${this._schema}
                .pendingChanges=${this._pendingChanges}
                .validationErrors=${this._validationErrors}
                .expertMode=${this._expertMode}
                .entryId=${this.entryId}
                .interfaceId=${this.interfaceId}
                .channelAddress=${this.channelAddress}
                @value-changed=${this._handleValueChanged}
              ></hm-config-form>
            `:j}
      ${this.editable?O`
              <div class="action-bar-split action-bar-sticky">
                <div class="action-bar-left">
                  <ha-icon-button
                    data-action="undo"
                    @click=${this._handleUndo}
                    .disabled=${!this._canUndo||this._saving}
                    .label=${this._l("channel_config.undo")}
                    .path=${"M12.5,8C9.85,8 7.45,9 5.6,10.6L2,7V16H11L7.38,12.38C8.77,11.22 10.54,10.5 12.5,10.5C16.04,10.5 19.05,12.81 20.1,16L22.47,15.22C21.08,11.03 17.15,8 12.5,8Z"}
                  ></ha-icon-button>
                  <ha-icon-button
                    data-action="redo"
                    @click=${this._handleRedo}
                    .disabled=${!this._canRedo||this._saving}
                    .label=${this._l("channel_config.redo")}
                    .path=${"M18.4,10.6C16.55,9 14.15,8 11.5,8C6.85,8 2.92,11.03 1.54,15.22L3.9,16C4.95,12.81 7.95,10.5 11.5,10.5C13.45,10.5 15.23,11.22 16.62,12.38L13,16H22V7L18.4,10.6Z"}
                  ></ha-icon-button>
                </div>
                <div class="action-bar-right">
                  <ha-button
                    outlined
                    data-action="reset-defaults"
                    @click=${this._handleResetDefaults}
                    .disabled=${this._saving}
                  >
                    ${this._l("channel_config.reset_defaults")}
                  </ha-button>
                  <ha-button
                    outlined
                    @click=${this._handleDiscard}
                    .disabled=${!this._isDirty||this._saving}
                  >
                    ${this._l("channel_config.discard")}
                  </ha-button>
                  <ha-button
                    raised
                    data-action="save"
                    @click=${this._handleSave}
                    .disabled=${!this._isDirty||this._saving}
                  >
                    ${this._l(this._saving?"channel_config.saving":"channel_config.save")}
                  </ha-button>
                </div>
              </div>
            `:j}
    `}static{this.styles=[Se,n`
      .config-header {
        display: flex;
        align-items: center;
        gap: 16px;
        margin-bottom: 16px;
      }

      .device-icon {
        height: 48px;
        width: 48px;
        object-fit: contain;
        flex-shrink: 0;
      }

      :host(.dark-theme) .device-icon {
        filter: invert(1) hue-rotate(180deg);
      }

      .config-header-text h2 {
        margin: 8px 0 4px;
        font-size: 20px;
        font-weight: 400;
      }

      ha-icon-button[disabled] {
        opacity: 0.5;
      }

      .expert-toggle {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 16px;
      }

      .expert-label {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 13px;
        color: var(--primary-text-color);
        cursor: pointer;
      }

      .expert-hint {
        font-size: 12px;
        color: var(--secondary-text-color);
      }

      .action-bar-split {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 16px;
        border-top: 1px solid var(--divider-color);
      }

      .action-bar-left,
      .action-bar-right {
        display: flex;
        gap: 8px;
      }

      @media (max-width: 600px) {
        .action-bar-split {
          flex-direction: column;
          gap: 12px;
        }

        .action-bar-left,
        .action-bar-right {
          width: 100%;
          justify-content: stretch;
        }

        .action-bar-right {
          flex-direction: column;
        }

        .action-bar-right ha-button {
          width: 100%;
        }
      }
    `]}};e([he({attribute:!1})],oi.prototype,"hass",void 0),e([he()],oi.prototype,"entryId",void 0),e([he()],oi.prototype,"interfaceId",void 0),e([he()],oi.prototype,"channelAddress",void 0),e([he()],oi.prototype,"channelType",void 0),e([he()],oi.prototype,"paramsetKey",void 0),e([he()],oi.prototype,"deviceName",void 0),e([he({type:Boolean})],oi.prototype,"editable",void 0),e([_e()],oi.prototype,"_schema",void 0),e([_e()],oi.prototype,"_pendingChanges",void 0),e([_e()],oi.prototype,"_loading",void 0),e([_e()],oi.prototype,"_saving",void 0),e([_e()],oi.prototype,"_error",void 0),e([_e()],oi.prototype,"_validationErrors",void 0),e([_e()],oi.prototype,"_expertMode",void 0),e([_e()],oi.prototype,"_canUndo",void 0),e([_e()],oi.prototype,"_canRedo",void 0),oi=e([we("hm-channel-config")],oi);let li=class extends oe{constructor(){super(...arguments),this.entryId="",this.interfaceId="",this.deviceAddress="",this.deviceName="",this.editable=!0,this._links=[],this._loading=!0,this._error="",this._sortColumn="channel",this._sortAsc=!0,this._swipeX=0,this._touchStartX=0,this._touchStartY=0,this._isSwiping=!1,this._isScrolling=!1}updated(e){(e.has("entryId")||e.has("deviceAddress")||e.has("interfaceId"))&&this.entryId&&this.deviceAddress&&this.interfaceId&&this._fetchLinks()}async _fetchLinks(){this._loading=!0,this._error="";try{this._links=await async function(e,t,i,s){return(await e.callWS({type:"homematicip_local/config/list_device_links",entry_id:t,interface_id:i,device_address:s})).links}(this.hass,this.entryId,this.interfaceId,this.deviceAddress)}catch(e){this._error=Ee(e)}finally{this._loading=!1}}_l(e,t){return Bt(this.hass,e,t)}_handleBack(){this.dispatchEvent(new CustomEvent("back",{bubbles:!0,composed:!0}))}_handleAddLink(){this.dispatchEvent(new CustomEvent("add-link",{detail:{deviceAddress:this.deviceAddress,interfaceId:this.interfaceId},bubbles:!0,composed:!0}))}_handleConfigure(e){this.dispatchEvent(new CustomEvent("configure-link",{detail:{senderAddress:e.sender_address,receiverAddress:e.receiver_address,interfaceId:this.interfaceId,senderDeviceName:e.sender_device_name,senderDeviceModel:e.sender_device_model,senderChannelTypeLabel:e.sender_channel_type_label,receiverDeviceName:e.receiver_device_name,receiverDeviceModel:e.receiver_device_model,receiverChannelTypeLabel:e.receiver_channel_type_label},bubbles:!0,composed:!0}))}async _handleDelete(e){if(await Zt(0,{title:this._l("device_links.delete_confirm_title"),text:this._l("device_links.delete_confirm_text",{sender:e.sender_address,receiver:e.receiver_address}),confirmText:this._l("device_links.delete"),dismissText:this._l("common.cancel"),destructive:!0}))try{await async function(e,t,i,s){return e.callWS({type:"homematicip_local/config/remove_link",entry_id:t,sender_channel_address:i,receiver_channel_address:s})}(this.hass,this.entryId,e.sender_address,e.receiver_address),qt(this,{message:this._l("device_links.delete_success")}),await this._fetchLinks()}catch{qt(this,{message:this._l("device_links.delete_failed")})}}_onTouchStart(e,t){if(!this.editable)return;const i=e.touches[0];this._touchStartX=i.clientX,this._touchStartY=i.clientY,this._isSwiping=!1,this._isScrolling=!1,this._swipingLinkKey=t,this._swipeX=0}_onTouchMove(e){if(!this._swipingLinkKey)return;const t=e.touches[0],i=t.clientX-this._touchStartX;if(!this._isSwiping&&!this._isScrolling){if(Math.abs(t.clientY-this._touchStartY)>10)return this._isScrolling=!0,this._swipingLinkKey=void 0,void(this._swipeX=0);Math.abs(i)>10&&(this._isSwiping=!0)}this._isScrolling||this._isSwiping&&(e.preventDefault(),this._swipeX=Math.min(0,i))}_onTouchEnd(e){this._swipingLinkKey&&this._isSwiping?Math.abs(this._swipeX)>=120?(this._handleDelete(e),this._resetSwipe()):(this._swipeX=0,setTimeout(()=>this._resetSwipe(),200)):this._resetSwipe()}_resetSwipe(){this._swipingLinkKey=void 0,this._swipeX=0,this._isSwiping=!1,this._isScrolling=!1}_setSortColumn(e){this._sortColumn===e?this._sortAsc=!this._sortAsc:(this._sortColumn=e,this._sortAsc=!0)}get _sortedLinks(){const e=this._sortAsc?1:-1;return[...this._links].sort((t,i)=>{switch(this._sortColumn){case"sender":return e*t.sender_device_name.localeCompare(i.sender_device_name);case"receiver":return e*t.receiver_device_name.localeCompare(i.receiver_device_name);case"channel":{const s=t.sender_address.startsWith(this.deviceAddress)?t.sender_address:t.receiver_address,a=i.sender_address.startsWith(this.deviceAddress)?i.sender_address:i.receiver_address,r=parseInt(s.split(":").pop()??"0"),n=parseInt(a.split(":").pop()??"0");return e*(r-n)}default:return 0}})}_groupByChannel(){const e=new Map;for(const t of this._sortedLinks){const i=(t.sender_address.startsWith(this.deviceAddress)?t.sender_address:t.receiver_address).split(":").pop()??"";e.has(i)||e.set(i,[]),e.get(i).push(t)}return e}render(){return O`
      <ha-icon-button
        class="back-button"
        .path=${"M20,11V13H8L13.5,18.5L12.08,19.92L4.16,12L12.08,4.08L13.5,5.5L8,11H20Z"}
        @click=${this._handleBack}
        .label=${this._l("common.back")}
      ></ha-icon-button>

      <div class="links-header">
        <h2>${this._l("device_links.title")}</h2>
        <div class="device-info">
          ${this._l("device_links.subtitle",{device:this.deviceName||this.deviceAddress})}
        </div>
      </div>

      ${this.editable?O`
            <ha-button class="add-link-btn" @click=${this._handleAddLink}>
              <ha-icon slot="icon" .icon=${"mdi:plus"}></ha-icon>
              ${this._l("device_links.add_link")}
            </ha-button>
          `:j}
      ${this._links.length>0?O`
            <div class="sort-bar">
              <span class="sort-label">${this._l("device_links.sort_by")}:</span>
              <button
                class="sort-button ${"channel"===this._sortColumn?"active":""}"
                @click=${()=>this._setSortColumn("channel")}
              >
                ${this._l("device_links.sort_channel")}
                ${"channel"===this._sortColumn?O`<ha-icon
                      .icon=${this._sortAsc?"mdi:arrow-up":"mdi:arrow-down"}
                    ></ha-icon>`:j}
              </button>
              <button
                class="sort-button ${"sender"===this._sortColumn?"active":""}"
                @click=${()=>this._setSortColumn("sender")}
              >
                ${this._l("device_links.sort_sender")}
                ${"sender"===this._sortColumn?O`<ha-icon
                      .icon=${this._sortAsc?"mdi:arrow-up":"mdi:arrow-down"}
                    ></ha-icon>`:j}
              </button>
              <button
                class="sort-button ${"receiver"===this._sortColumn?"active":""}"
                @click=${()=>this._setSortColumn("receiver")}
              >
                ${this._l("device_links.sort_receiver")}
                ${"receiver"===this._sortColumn?O`<ha-icon
                      .icon=${this._sortAsc?"mdi:arrow-up":"mdi:arrow-down"}
                    ></ha-icon>`:j}
              </button>
            </div>
          `:j}
      ${this._loading?O`<div class="loading">${this._l("common.loading")}</div>`:this._error?O`<div class="error">
              ${this._error}
              <br />
              <ha-button outlined @click=${this._fetchLinks}>
                ${this._l("common.retry")}
              </ha-button>
            </div>`:0===this._links.length?O`<div class="empty-state">
                <ha-icon class="empty-icon" .icon=${"mdi:link-off"}></ha-icon>
                <div class="empty-message">${this._l("device_links.empty")}</div>
                <span class="empty-hint">${this._l("device_links.empty_hint")}</span>
                ${this.editable?O`
                      <ha-button class="empty-action" @click=${this._handleAddLink}>
                        <ha-icon slot="icon" .icon=${"mdi:plus"}></ha-icon>
                        ${this._l("device_links.add_link")}
                      </ha-button>
                    `:j}
              </div>`:this._renderGroupedLinks()}
    `}_renderGroupedLinks(){const e=this._groupByChannel(),t=[...e.keys()].sort((e,t)=>parseInt(e)-parseInt(t));return O`
      ${t.map(t=>{const i=e.get(t);return O`
          <div class="link-channel-group">
            <div class="link-channel-header">
              ${this._l("device_links.channel_group",{channel:t})}
            </div>
            ${i.map(e=>this._renderLinkCard(e))}
          </div>
        `})}
    `}_renderLinkCard(e){const t="outgoing"===e.direction,i=`${e.sender_address}-${e.receiver_address}`,s=this._swipingLinkKey===i,a=s?this._swipeX:0;return O`
      <div class="link-card-wrapper">
        ${s&&a<-40?O`<div class="swipe-delete-bg">
              <ha-icon .icon=${"mdi:delete"}></ha-icon>
            </div>`:""}
        <div
          class="link-card ${t?"outgoing":"incoming"} ${s&&this._isSwiping?"swiping":""}"
          style=${s&&this._isSwiping?`transform: translateX(${a}px)`:""}
          @touchstart=${e=>this._onTouchStart(e,i)}
          @touchmove=${e=>this._onTouchMove(e)}
          @touchend=${()=>this._onTouchEnd(e)}
        >
          <div class="link-direction">
            <span class="direction-badge ${e.direction}">
              ${this._l(t?"device_links.outgoing":"device_links.incoming")}
            </span>
          </div>
          <div class="link-info">
            <div class="link-endpoints">
              <div class="link-endpoint-info">
                <span class="link-device-name">
                  ${e.sender_channel_name||e.sender_channel_type_label||e.sender_device_name}
                </span>
                <span class="link-device-detail">
                  ${e.sender_device_name} · ${e.sender_device_model}
                </span>
                <span class="link-endpoint-address">${e.sender_address}</span>
              </div>
              <ha-icon class="link-arrow" .icon=${"mdi:arrow-right"}></ha-icon>
              <div class="link-endpoint-info">
                <span class="link-device-name">
                  ${e.receiver_channel_name||e.receiver_channel_type_label||e.receiver_device_name}
                </span>
                <span class="link-device-detail">
                  ${e.receiver_device_name} · ${e.receiver_device_model}
                </span>
                <span class="link-endpoint-address">${e.receiver_address}</span>
              </div>
            </div>
            ${e.name?O`<div class="link-name">"${e.name}"</div>`:j}
          </div>
          ${this.editable?O`
                <div class="link-actions">
                  <ha-button outlined @click=${()=>this._handleConfigure(e)}>
                    ${this._l("device_links.configure")}
                  </ha-button>
                  <ha-button outlined class="destructive" @click=${()=>this._handleDelete(e)}>
                    ${this._l("device_links.delete")}
                  </ha-button>
                </div>
              `:j}
        </div>
      </div>
    `}static{this.styles=[Se,n`
      .links-header {
        margin-bottom: 16px;
      }

      .links-header h2 {
        margin: 8px 0 4px;
        font-size: 20px;
        font-weight: 400;
      }

      .add-link-btn {
        margin-bottom: 16px;
      }

      .sort-bar {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 16px;
        flex-wrap: wrap;
      }

      .sort-label {
        font-size: 13px;
        color: var(--secondary-text-color);
      }

      .sort-button {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 4px 12px;
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 16px;
        background: none;
        color: var(--primary-text-color);
        font-size: 13px;
        cursor: pointer;
        transition:
          background-color 0.1s,
          border-color 0.1s;
      }

      .sort-button:hover {
        background-color: var(--secondary-background-color, #f5f5f5);
      }

      .sort-button.active {
        border-color: var(--primary-color, #03a9f4);
        color: var(--primary-color, #03a9f4);
        font-weight: 500;
      }

      .sort-button ha-icon {
        --ha-icon-display-size: 14px;
      }

      .link-channel-group {
        margin-bottom: 16px;
      }

      .link-channel-header {
        font-size: 14px;
        font-weight: 500;
        color: var(--secondary-text-color);
        padding: 8px 0;
        border-bottom: 1px solid var(--divider-color);
        margin-bottom: 8px;
      }

      /* Swipe-to-delete wrapper */
      .link-card-wrapper {
        position: relative;
        overflow: hidden;
        border-radius: 8px;
        margin-bottom: 8px;
      }

      .swipe-delete-bg {
        position: absolute;
        right: 0;
        top: 0;
        bottom: 0;
        width: 80px;
        background: var(--error-color, #db4437);
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        border-radius: 0 8px 8px 0;
      }

      .swipe-delete-bg ha-icon {
        --ha-icon-display-size: 24px;
        color: white;
      }

      .link-card.swiping {
        transition: none !important;
      }

      .link-card {
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 8px;
        padding: 12px 16px;
      }

      .link-card.outgoing {
        border-left: 3px solid var(--primary-color, #03a9f4);
      }

      .link-card.incoming {
        border-left: 3px solid var(--secondary-text-color, #888);
      }

      .direction-badge {
        font-size: 11px;
        padding: 2px 8px;
        border-radius: 12px;
        text-transform: uppercase;
      }

      .direction-badge.outgoing {
        background: var(--primary-color, #03a9f4);
        color: #fff;
      }

      .direction-badge.incoming {
        background: var(--secondary-text-color, #888);
        color: #fff;
      }

      .link-endpoints {
        display: flex;
        align-items: center;
        gap: 12px;
        margin: 8px 0 4px;
      }

      .link-endpoint-info {
        display: flex;
        flex-direction: column;
        gap: 1px;
        min-width: 0;
      }

      .link-device-name {
        font-size: 14px;
        font-weight: 500;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .link-device-detail {
        font-size: 12px;
        color: var(--secondary-text-color);
      }

      .link-endpoint-address {
        font-family: monospace;
        font-size: 12px;
        color: var(--secondary-text-color);
        overflow-wrap: break-word;
        word-break: break-all;
      }

      .empty-icon {
        --ha-icon-display-size: 48px;
        color: var(--secondary-text-color);
        opacity: 0.5;
        margin-bottom: 12px;
      }

      .empty-message {
        font-size: 16px;
        margin-bottom: 4px;
      }

      .empty-hint {
        font-size: 13px;
        color: var(--secondary-text-color);
      }

      .empty-action {
        margin-top: 16px;
      }

      .link-arrow {
        --ha-icon-display-size: 20px;
        color: var(--secondary-text-color);
        flex-shrink: 0;
      }

      .link-name {
        font-size: 12px;
        font-style: italic;
        color: var(--secondary-text-color);
        margin-top: 4px;
      }

      .link-actions {
        display: flex;
        gap: 8px;
        margin-top: 8px;
        padding-top: 8px;
        border-top: 1px solid var(--divider-color, #e0e0e0);
      }

      .destructive {
        --ha-button-color: var(--error-color, #db4437);
      }

      @media (max-width: 600px) {
        .link-endpoints {
          flex-direction: column;
          align-items: flex-start;
          gap: 4px;
        }

        .link-arrow {
          align-self: center;
        }

        .link-actions {
          flex-direction: column;
        }

        .link-actions ha-button {
          width: 100%;
        }
      }

      /* Touch device optimizations */
      @media (hover: none) and (pointer: coarse) {
        .link-card:not(.swiping) {
          transition: transform 0.2s ease-out;
        }
      }
    `]}};e([he({attribute:!1})],li.prototype,"hass",void 0),e([he()],li.prototype,"entryId",void 0),e([he()],li.prototype,"interfaceId",void 0),e([he()],li.prototype,"deviceAddress",void 0),e([he()],li.prototype,"deviceName",void 0),e([he({type:Boolean})],li.prototype,"editable",void 0),e([_e()],li.prototype,"_links",void 0),e([_e()],li.prototype,"_loading",void 0),e([_e()],li.prototype,"_error",void 0),e([_e()],li.prototype,"_sortColumn",void 0),e([_e()],li.prototype,"_sortAsc",void 0),e([_e()],li.prototype,"_swipingLinkKey",void 0),e([_e()],li.prototype,"_swipeX",void 0),li=e([we("hm-device-links")],li);const di=[{base:0,multiplierSeconds:.1,labelKey:"time_selector.unit_100ms"},{base:1,multiplierSeconds:1,labelKey:"time_selector.unit_seconds"},{base:2,multiplierSeconds:5,labelKey:"time_selector.unit_5seconds"},{base:3,multiplierSeconds:10,labelKey:"time_selector.unit_10seconds"},{base:4,multiplierSeconds:60,labelKey:"time_selector.unit_minutes"},{base:5,multiplierSeconds:300,labelKey:"time_selector.unit_5minutes"},{base:6,multiplierSeconds:600,labelKey:"time_selector.unit_10minutes"},{base:7,multiplierSeconds:3600,labelKey:"time_selector.unit_hours"}];let ci=class extends oe{constructor(){super(...arguments),this.baseValue=0,this.factorValue=0,this.presets=[],this.modified=!1,this._isCustom=!1}_l(e){return Bt(this.hass,e)}get _lang(){return this.hass?.config?.language??"en"}get _effectivePresets(){const e=[...this.presets],t=e.some(e=>0===e.base&&0===e.factor),i=e.some(e=>7===e.base&&31===e.factor);return t||e.unshift({base:0,factor:0,label:this._l("time_selector.unit_inactive")}),i||e.push({base:7,factor:31,label:this._l("time_selector.permanent")}),e}get _matchesPreset(){return this._effectivePresets.some(e=>e.base===this.baseValue&&e.factor===this.factorValue)}_getDurationText(e,t){const i=di.find(t=>t.base===e);return i&&0!==i.multiplierSeconds&&0!==t?function(e,t){if(e<=0)return"";const i="de"===t,s=Math.floor(e/3600),a=Math.floor(e%3600/60),r=e%60,n=Math.round(e%1*1e3),o=[];return s>0&&o.push(i?`${s} Std.`:`${s}h`),a>0&&o.push(i?`${a} Min.`:`${a}min`),r>=1?o.push(i?`${Math.floor(r)} Sek.`:`${Math.floor(r)}s`):n>0&&0===s&&0===a&&o.push(`${n}ms`),o.length>0?`= ${o.join(" ")}`:""}(i.multiplierSeconds*t,this._lang):""}_emitChange(e,t,i){this.dispatchEvent(new CustomEvent("value-changed",{detail:{parameterId:e,value:t,currentValue:i},bubbles:!0,composed:!0}))}_handlePresetChange(e){e.stopPropagation();const t=e.detail.value;if(!t||"custom"===t)return void(this._isCustom=!0);this._isCustom=!1;const[i,s]=t.split("-"),a=Number(i),r=Number(s);a===this.baseValue&&r===this.factorValue||(this._emitChange(this.baseParam.id,a,this.baseParam.current_value),this._emitChange(this.factorParam.id,r,this.factorParam.current_value))}_handleUnitChange(e){e.stopPropagation();const t=e.detail.value;if(null==t)return;const i=Number(t);i!==this.baseValue&&this._emitChange(this.baseParam.id,i,this.baseParam.current_value)}_handleValueChange(e){const t=Number(e.target.value);this._emitChange(this.factorParam.id,t,this.factorParam.current_value)}render(){const e=this.baseParam.label.replace(/ Base$/,"").replace(/ Basis$/,""),t=this._matchesPreset,i=this._isCustom&&!t,s=this._getDurationText(this.baseValue,this.factorValue);return O`
      <div class="time-selector">
        <div class="parameter-row">
          <div class="parameter-label">
            ${e} ${this.modified?O`<span class="modified-dot"></span>`:j}
          </div>
          <div class="parameter-control">
            <ha-select
              .value=${t?`${this.baseValue}-${this.factorValue}`:"custom"}
              .options=${[...this._effectivePresets.map(e=>({value:`${e.base}-${e.factor}`,label:e.label})),{value:"custom",label:this._l("link_config.custom_time")}]}
              @selected=${this._handlePresetChange}
              @closed=${e=>e.stopPropagation()}
            ></ha-select>
          </div>
        </div>
        ${t&&s?O`<div class="duration-hint">${s}</div>`:j}
        ${i||!t?O`
              <div class="custom-time-inputs">
                <div class="custom-field">
                  <label class="custom-label">${this._l("time_selector.unit")}:</label>
                  <ha-select
                    .value=${String(this.baseValue)}
                    .options=${di.map(e=>({value:String(e.base),label:this._l(e.labelKey)}))}
                    @selected=${this._handleUnitChange}
                    @closed=${e=>e.stopPropagation()}
                  ></ha-select>
                </div>
                <div class="custom-field">
                  <label class="custom-label">${this._l("time_selector.value")}:</label>
                  <input
                    type="number"
                    min="0"
                    max="31"
                    .value=${String(this.factorValue)}
                    @change=${this._handleValueChange}
                  />
                </div>
                ${s?O`<div class="duration-hint">${s}</div>`:j}
              </div>
            `:j}
      </div>
    `}static{this.styles=[Se,n`
      .time-selector {
        margin-bottom: 4px;
      }

      ha-select {
        min-width: 120px;
      }

      .custom-time-inputs {
        display: flex;
        flex-direction: column;
        gap: 8px;
        padding: 8px 0 4px;
        margin-left: 16px;
      }

      .custom-field {
        display: flex;
        align-items: center;
        gap: 8px;
      }

      .custom-label {
        font-size: 13px;
        color: var(--secondary-text-color);
        min-width: 70px;
      }

      .custom-field ha-select {
        min-width: 160px;
      }

      .custom-time-inputs input[type="number"] {
        width: 70px;
        padding: 4px 8px;
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 4px;
        font-size: 14px;
        background: var(--card-background-color, #fff);
        color: var(--primary-text-color);
      }

      .duration-hint {
        font-size: 13px;
        color: var(--secondary-text-color);
        padding: 4px 0 0 16px;
        font-style: italic;
      }

      @media (max-width: 600px) {
        ha-select {
          width: 100%;
          box-sizing: border-box;
        }
      }
    `]}};e([he({attribute:!1})],ci.prototype,"hass",void 0),e([he({attribute:!1})],ci.prototype,"baseParam",void 0),e([he({attribute:!1})],ci.prototype,"factorParam",void 0),e([he({type:Number})],ci.prototype,"baseValue",void 0),e([he({type:Number})],ci.prototype,"factorValue",void 0),e([he({attribute:!1})],ci.prototype,"presets",void 0),e([he({type:Boolean})],ci.prototype,"modified",void 0),e([_e()],ci.prototype,"_isCustom",void 0),ci=e([we("hm-time-selector")],ci);let hi=class extends oe{constructor(){super(...arguments),this.entryId="",this.interfaceId="",this.senderAddress="",this.receiverAddress="",this.senderDeviceName="",this.senderDeviceModel="",this.senderChannelTypeLabel="",this.receiverDeviceName="",this.receiverDeviceModel="",this.receiverChannelTypeLabel="",this.editable=!0,this._receiverSchema=null,this._senderSchema=null,this._receiverPendingChanges=new Map,this._senderPendingChanges=new Map,this._loading=!0,this._saving=!1,this._error="",this._validationErrors={},this._senderValidationErrors={},this._profiles=null,this._activeProfileId=0,this._selectedProfileId=0,this._testing=!1,this._activeKeypressTab="short",this._unsavedGuard=new Jt(this,{isDirty:()=>this._isDirty,promptDiscard:()=>this._promptDiscard()})}updated(e){(e.has("senderAddress")||e.has("receiverAddress")||e.has("entryId"))&&this.entryId&&this.senderAddress&&this.receiverAddress&&this._fetchSchemas()}async _fetchSchemas(){this._loading=!0,this._error="",this._receiverPendingChanges=new Map,this._senderPendingChanges=new Map,this._validationErrors={},this._senderValidationErrors={};try{const[e,t,i]=await Promise.all([Le(this.hass,this.entryId,this.interfaceId,this.senderAddress,this.receiverAddress),Le(this.hass,this.entryId,this.interfaceId,this.receiverAddress,this.senderAddress).catch(()=>null),Ne(this.hass,this.entryId,this.interfaceId,this.senderAddress,this.receiverAddress)]);this._receiverSchema=e,this._senderSchema=t,this._profiles=i?.profiles??null,this._activeProfileId=i?.active_profile_id??0,this._selectedProfileId=this._activeProfileId}catch(e){this._error=Ee(e)}finally{this._loading=!1}}_l(e,t){return Bt(this.hass,e,t)}get _isDirty(){return this._receiverPendingChanges.size>0||this._senderPendingChanges.size>0}get _filteredReceiverSchema(){if(!this._receiverSchema||!this._profiles||0===this._selectedProfileId)return this._receiverSchema;const e=this._profiles.find(e=>e.id===this._selectedProfileId);if(!e)return this._receiverSchema;const t=new Set(e.editable_params),i=this._receiverSchema.sections.map(e=>({...e,parameters:e.parameters.filter(e=>t.has(e.id))})).filter(e=>e.parameters.length>0);return{...this._receiverSchema,sections:i}}get _groupedReceiverParams(){const e=this._filteredReceiverSchema;if(!e)return null;const t=e.sections.flatMap(e=>e.parameters);return t.some(e=>e.keypress_group)?{short:t.filter(e=>"short"===e.keypress_group),long:t.filter(e=>"long"===e.keypress_group),common:t.filter(e=>"common"===e.keypress_group||!e.keypress_group)}:null}_getEffectiveValue(e){return this._receiverPendingChanges.has(e.id)?this._receiverPendingChanges.get(e.id):e.current_value}_isModified(e){return this._receiverPendingChanges.has(e.id)}_emitReceiverChange(e,t){const i=this._findParameter(this._receiverSchema,e),s=i?.current_value;t===s?this._receiverPendingChanges.delete(e):this._receiverPendingChanges.set(e,t),this._receiverPendingChanges=new Map(this._receiverPendingChanges)}_handleProfileChange(e){e.stopPropagation();const t=parseInt(e.detail.value,10);if(Number.isNaN(t)||t===this._selectedProfileId)return;if(this._selectedProfileId=t,0===t||!this._profiles)return;const i=this._profiles.find(e=>e.id===t);if(!i)return;const s=new Map;for(const[e,t]of Object.entries(i.fixed_params)){const i=this._findParameter(this._receiverSchema,e);i&&i.current_value!==t&&s.set(e,t)}for(const[e,t]of Object.entries(i.default_values)){const i=this._findParameter(this._receiverSchema,e);i&&i.current_value!==t&&s.set(e,t)}this._receiverPendingChanges=s}async _handleTestProfile(){if(this._testing||!this.editable||0===this._selectedProfileId)return;const{entryId:e,interfaceId:t,senderAddress:i,receiverAddress:s}=this,a=this._selectedProfileId,r=this._profiles?.find(e=>e.id===a);if(await Zt(0,{title:this._l("link_config.test_profile"),text:this._l("link_config.test_profile_confirm",{profile:r?.name??a,sender:i,receiver:s}),confirmText:this._l("link_config.test_profile"),dismissText:this._l("common.cancel")})){this._testing=!0;try{await async function(e,t,i,s,a,r){return e.callWS({type:"homematicip_local/config/test_link_profile",entry_id:t,interface_id:i,sender_channel_address:s,receiver_channel_address:a,profile_id:r})}(this.hass,e,t,i,s,a),qt(this,{message:this._l("link_config.test_profile_success")})}catch{qt(this,{message:this._l("link_config.test_profile_failed")})}finally{this._testing=!1}}}_handleReceiverValueChanged(e){const{parameterId:t,value:i,currentValue:s}=e.detail;i===s?this._receiverPendingChanges.delete(t):this._receiverPendingChanges.set(t,i),this._receiverPendingChanges=new Map(this._receiverPendingChanges)}_handleSenderValueChanged(e){const{parameterId:t,value:i,currentValue:s}=e.detail;i===s?this._senderPendingChanges.delete(t):this._senderPendingChanges.set(t,i),this._senderPendingChanges=new Map(this._senderPendingChanges)}_handleDiscard(){this._receiverPendingChanges=new Map,this._senderPendingChanges=new Map,this._validationErrors={},this._senderValidationErrors={},this._selectedProfileId=this._activeProfileId}async _handleSave(){if(!this._isDirty||this._saving)return;const e=[...[...this._receiverPendingChanges].map(e=>[this._receiverSchema,...e]),...[...this._senderPendingChanges].map(e=>[this._senderSchema,...e])],t=e.length,i=e.map(([e,t,i])=>{const s=this._findParameter(e,t);return`${s?.label??t}: ${s?.current_value??"?"} → ${i}`}).join("\n");if(await Zt(0,{title:this._l("link_config.confirm_save_title"),text:`${this._l("link_config.confirm_save_text",{count:t})}\n\n${i}`,confirmText:this._l("common.save"),dismissText:this._l("common.cancel")})){this._saving=!0,this._validationErrors={},this._senderValidationErrors={};try{const e=[];this._receiverPendingChanges.size>0&&e.push(ze(this.hass,this.entryId,this.interfaceId,this.senderAddress,this.receiverAddress,Object.fromEntries(this._receiverPendingChanges))),this._senderPendingChanges.size>0&&e.push(ze(this.hass,this.entryId,this.interfaceId,this.receiverAddress,this.senderAddress,Object.fromEntries(this._senderPendingChanges))),await Promise.all(e),this._receiverPendingChanges=new Map,this._senderPendingChanges=new Map,qt(this,{message:this._l("link_config.save_success")}),await this._fetchSchemas()}catch(e){this._error=Ee(e),qt(this,{message:this._l("link_config.save_failed")})}finally{this._saving=!1}}}_findParameter(e,t){return e?.sections.flatMap(e=>e.parameters).find(e=>e.id===t)}async _promptDiscard(){return Zt(0,{title:this._l("link_config.unsaved_title"),text:this._l("link_config.unsaved_warning"),confirmText:this._l("link_config.discard"),dismissText:this._l("common.cancel"),destructive:!0})}async _handleBack(){this._isDirty&&!await this._promptDiscard()||this.dispatchEvent(new CustomEvent("back",{bubbles:!0,composed:!0}))}_hasReceiverParams(){return(this._filteredReceiverSchema?.sections.length??0)>0}_hasSenderParams(){return(this._senderSchema?.sections.length??0)>0}_renderProfileSelector(){if(!this._profiles)return j;const e=this._profiles.find(e=>e.id===this._selectedProfileId),t=e?.description||"";return O`
      <div class="profile-selector">
        <div class="profile-selector-row">
          <ha-select
            .label=${this._l("link_config.profile")}
            .value=${String(this._selectedProfileId)}
            .options=${this._profiles.map(e=>({value:String(e.id),label:e.name}))}
            @selected=${this._handleProfileChange}
            @closed=${e=>e.stopPropagation()}
          ></ha-select>
          ${this._selectedProfileId>0&&this.editable?O`
                  <ha-button
                    data-action="test-profile"
                    @click=${this._handleTestProfile}
                    .disabled=${this._testing}
                  >
                    ${this._l(this._testing?"common.loading":"link_config.test_profile")}
                  </ha-button>
                `:j}
        </div>
        ${t?O`<p class="profile-description">${t}</p>`:j}
      </div>
    `}_renderParamList(e){const t=new Map,i=[];for(const s of e)if(s.time_pair_id&&s.id.toUpperCase().endsWith("_TIME_BASE")){const e=t.get(s.time_pair_id)??{};e.base=s,t.set(s.time_pair_id,e)}else if(s.time_pair_id&&s.id.toUpperCase().endsWith("_TIME_FACTOR")){const e=t.get(s.time_pair_id)??{};e.factor=s,t.set(s.time_pair_id,e)}else s.hidden_by_default&&0!==this._selectedProfileId||i.push(s);return O`
      ${[...t.entries()].map(([,e])=>e.base&&e.factor?O`
              <hm-time-selector
                .hass=${this.hass}
                .baseParam=${e.base}
                .factorParam=${e.factor}
                .baseValue=${this._getEffectiveValue(e.base)}
                .factorValue=${this._getEffectiveValue(e.factor)}
                .presets=${e.base.time_presets??[]}
                .modified=${this._isModified(e.base)||this._isModified(e.factor)}
                @value-changed=${this._handleReceiverValueChanged}
              ></hm-time-selector>
            `:j)}
      ${i.map(e=>e.display_as_percent&&e.has_last_value?this._renderLevelParam(e):O`
              <hm-form-parameter
                .hass=${this.hass}
                .parameter=${e}
                .value=${this._getEffectiveValue(e)}
                .modified=${this._isModified(e)}
                @value-changed=${this._handleReceiverValueChanged}
              ></hm-form-parameter>
            `)}
    `}_renderLevelParam(e){const t=this._getEffectiveValue(e),i=t>1,s=i?100:Math.round(100*t);return O`
      <div class="level-param">
        <div class="parameter-row">
          <div class="parameter-label">
            ${e.label}
            ${this._isModified(e)?O`<span class="modified-dot"></span>`:j}
          </div>
          <div class="parameter-control level-controls">
            <label class="last-value-toggle">
              <ha-checkbox
                .checked=${i}
                @change=${t=>{this._emitReceiverChange(e.id,t.target.checked?1.005:1)}}
              ></ha-checkbox>
              ${this._l("link_config.last_value")}
            </label>
            ${i?j:O`
                    <div class="slider-group">
                      <input
                        type="range"
                        min="0"
                        max="100"
                        step="1"
                        .value=${String(s)}
                        @input=${t=>{const i=Number(t.target.value);this._emitReceiverChange(e.id,i/100)}}
                      />
                      <span class="percent-display">${s}%</span>
                    </div>
                  `}
          </div>
        </div>
      </div>
    `}_renderReceiverParams(){const e=this._groupedReceiverParams;if(e){const t=e.short.length>0,i=e.long.length>0,s=t&&i;return O`
        <div class="param-section">
          <h3>${this._l("link_config.receiver_params")}</h3>
          ${s?O`
                  <div class="keypress-tabs" role="tablist">
                    <div
                      class="tab ${"short"===this._activeKeypressTab?"active":""}"
                      role="tab"
                      tabindex=${"short"===this._activeKeypressTab?"0":"-1"}
                      aria-selected=${"short"===this._activeKeypressTab}
                      @click=${()=>{this._activeKeypressTab="short"}}
                      @keydown=${e=>{"ArrowRight"!==e.key&&"ArrowLeft"!==e.key||(e.preventDefault(),this._activeKeypressTab="short"===this._activeKeypressTab?"long":"short",this.updateComplete.then(()=>{const e=this.shadowRoot?.querySelector('.tab[aria-selected="true"]');e?.focus()}))}}
                    >
                      ${this._l("link_config.short_keypress")}
                    </div>
                    <div
                      class="tab ${"long"===this._activeKeypressTab?"active":""}"
                      role="tab"
                      tabindex=${"long"===this._activeKeypressTab?"0":"-1"}
                      aria-selected=${"long"===this._activeKeypressTab}
                      @click=${()=>{this._activeKeypressTab="long"}}
                      @keydown=${e=>{"ArrowRight"!==e.key&&"ArrowLeft"!==e.key||(e.preventDefault(),this._activeKeypressTab="short"===this._activeKeypressTab?"long":"short",this.updateComplete.then(()=>{const e=this.shadowRoot?.querySelector('.tab[aria-selected="true"]');e?.focus()}))}}
                    >
                      ${this._l("link_config.long_keypress")}
                    </div>
                  </div>
                  <div class="keypress-params" role="tabpanel">
                    ${this._renderParamList("short"===this._activeKeypressTab?e.short:e.long)}
                  </div>
                `:t?this._renderParamList(e.short):i?this._renderParamList(e.long):j}
          ${e.common.length>0?O` <div class="common-params">${this._renderParamList(e.common)}</div> `:j}
        </div>
      `}return O`
      <div class="param-section">
        <h3>${this._l("link_config.receiver_params")}</h3>
        <hm-config-form
          .hass=${this.hass}
          .schema=${this._filteredReceiverSchema}
          .pendingChanges=${this._receiverPendingChanges}
          .validationErrors=${this._validationErrors}
          @value-changed=${this._handleReceiverValueChanged}
        ></hm-config-form>
      </div>
    `}render(){return this._loading?O`<div class="loading">${this._l("common.loading")}</div>`:!this._error||this._receiverSchema||this._senderSchema?O`
      <ha-icon-button
        class="back-button"
        .path=${"M20,11V13H8L13.5,18.5L12.08,19.92L4.16,12L12.08,4.08L13.5,5.5L8,11H20Z"}
        @click=${this._handleBack}
        .label=${this._l("common.back")}
      ></ha-icon-button>

      <div class="config-header">
        <h2>${this._l("link_config.title")}</h2>
        <div class="link-info-bar">
          <div class="link-endpoint">
            <span class="link-label">${this._l("link_config.sender")}</span>
            <span class="link-device-name">
              ${this.senderChannelTypeLabel||this.senderDeviceName}
            </span>
            ${this.senderDeviceName?O`<span class="link-device-detail">
                    ${this.senderDeviceName} &middot; ${this.senderDeviceModel}
                  </span>`:j}
            <span class="link-address">${this.senderAddress}</span>
          </div>
          <ha-icon class="link-direction-arrow" .icon=${"mdi:arrow-right"}></ha-icon>
          <div class="link-endpoint">
            <span class="link-label">${this._l("link_config.receiver")}</span>
            <span class="link-device-name">
              ${this.receiverChannelTypeLabel||this.receiverDeviceName}
            </span>
            ${this.receiverDeviceName?O`<span class="link-device-detail">
                    ${this.receiverDeviceName} &middot; ${this.receiverDeviceModel}
                  </span>`:j}
            <span class="link-address">${this.receiverAddress}</span>
          </div>
        </div>
      </div>

      ${this._error?O`<div class="error">${this._error}</div>`:j}
      ${this._renderProfileSelector()}
      ${this._hasReceiverParams()?this._renderReceiverParams():j}
      ${this._hasSenderParams()?O`
              <div class="param-section">
                <h3>${this._l("link_config.sender_params")}</h3>
                <hm-config-form
                  .hass=${this.hass}
                  .schema=${this._senderSchema}
                  .pendingChanges=${this._senderPendingChanges}
                  .validationErrors=${this._senderValidationErrors}
                  @value-changed=${this._handleSenderValueChanged}
                ></hm-config-form>
              </div>
            `:j}
      ${this._hasReceiverParams()||this._hasSenderParams()?j:O`<div class="empty-state">${this._l("link_config.no_params")}</div>`}
      ${this.editable?O`
              <div class="action-bar action-bar-sticky">
                <ha-button
                  outlined
                  @click=${this._handleDiscard}
                  .disabled=${!this._isDirty||this._saving}
                >
                  ${this._l("link_config.discard")}
                </ha-button>
                <ha-button
                  raised
                  data-action="save"
                  @click=${this._handleSave}
                  .disabled=${!this._isDirty||this._saving}
                >
                  ${this._l(this._saving?"channel_config.saving":"common.save")}
                </ha-button>
              </div>
            `:j}
    `:O`<div class="error">
        ${this._error}
        <br />
        <ha-button outlined @click=${this._fetchSchemas}> ${this._l("common.retry")} </ha-button>
      </div>`}static{this.styles=[Se,n`
      .config-header {
        margin-bottom: 16px;
      }

      .config-header h2 {
        margin: 8px 0 4px;
        font-size: 20px;
        font-weight: 400;
      }

      .link-info-bar {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 12px;
        background: var(--secondary-background-color, #fafafa);
        border-radius: 8px;
        margin-top: 8px;
      }

      .link-endpoint {
        display: flex;
        flex-direction: column;
        gap: 2px;
      }

      .link-label {
        font-size: 11px;
        text-transform: uppercase;
        color: var(--secondary-text-color);
        font-weight: 500;
      }

      .link-device-name {
        font-size: 14px;
        font-weight: 500;
      }

      .link-device-detail {
        font-size: 12px;
        color: var(--secondary-text-color);
      }

      .link-address {
        font-family: monospace;
        font-size: 13px;
        color: var(--secondary-text-color);
        overflow-wrap: break-word;
        word-break: break-all;
      }

      .link-direction-arrow {
        --ha-icon-display-size: 24px;
        color: var(--primary-color, #03a9f4);
        flex-shrink: 0;
      }

      .profile-selector {
        margin: 16px 0;
        padding: 12px;
        background: var(--secondary-background-color, #fafafa);
        border-radius: 8px;
      }

      .profile-selector-row {
        display: flex;
        align-items: center;
        gap: 12px;
      }

      .profile-selector-row ha-select {
        flex: 1;
      }

      .profile-description {
        margin: 8px 0 0;
        font-size: 13px;
        color: var(--secondary-text-color);
        line-height: 1.4;
      }

      .param-section {
        margin-bottom: 24px;
      }

      .param-section h3 {
        font-size: 16px;
        font-weight: 500;
        margin: 16px 0 8px;
        padding-bottom: 8px;
        border-bottom: 1px solid var(--divider-color, #e0e0e0);
      }

      .empty-state {
        padding: 24px;
        text-align: center;
        color: var(--secondary-text-color);
      }

      /* Keypress tabs */
      .keypress-tabs {
        display: flex;
        gap: 0;
        margin-bottom: 16px;
        border-bottom: 2px solid var(--divider-color, #e0e0e0);
      }

      .tab {
        padding: 10px 20px;
        font-size: 14px;
        font-weight: 500;
        border-bottom: 2px solid transparent;
        margin-bottom: -2px;
        cursor: pointer;
        color: var(--secondary-text-color);
        transition:
          color 0.2s,
          border-color 0.2s;
        user-select: none;
      }

      .tab:hover,
      .tab:focus-visible {
        color: var(--primary-text-color);
      }

      .tab:focus-visible {
        outline: 2px solid var(--primary-color, #03a9f4);
        outline-offset: -2px;
      }

      .tab.active {
        color: var(--primary-color, #03a9f4);
        border-bottom-color: var(--primary-color, #03a9f4);
      }

      .keypress-params {
        padding: 4px 0;
        animation: fadeIn 0.15s ease-out;
      }

      @keyframes fadeIn {
        from {
          opacity: 0;
        }
        to {
          opacity: 1;
        }
      }

      .common-params {
        margin-top: 16px;
        padding-top: 12px;
        border-top: 1px solid var(--divider-color, #e0e0e0);
      }

      /* Level parameter */
      .level-param .level-controls {
        display: flex;
        flex-direction: column;
        gap: 8px;
        max-width: none;
      }

      .last-value-toggle {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 14px;
        cursor: pointer;
      }

      .last-value-toggle ha-checkbox {
        margin: -8px 0;
      }

      .slider-group {
        display: flex;
        align-items: center;
        gap: 8px;
      }

      .slider-group input[type="range"] {
        flex: 1;
        min-width: 80px;
      }

      .percent-display {
        font-size: 14px;
        font-weight: 500;
        min-width: 40px;
        text-align: right;
      }

      @media (max-width: 600px) {
        .link-info-bar {
          flex-direction: column;
          align-items: flex-start;
          gap: 8px;
        }

        .link-direction-arrow {
          align-self: center;
        }

        .keypress-tabs {
          width: 100%;
        }

        .tab {
          flex: 1;
          text-align: center;
        }
      }
    `]}};e([he({attribute:!1})],hi.prototype,"hass",void 0),e([he()],hi.prototype,"entryId",void 0),e([he()],hi.prototype,"interfaceId",void 0),e([he()],hi.prototype,"senderAddress",void 0),e([he()],hi.prototype,"receiverAddress",void 0),e([he()],hi.prototype,"senderDeviceName",void 0),e([he()],hi.prototype,"senderDeviceModel",void 0),e([he()],hi.prototype,"senderChannelTypeLabel",void 0),e([he()],hi.prototype,"receiverDeviceName",void 0),e([he()],hi.prototype,"receiverDeviceModel",void 0),e([he()],hi.prototype,"receiverChannelTypeLabel",void 0),e([he({type:Boolean})],hi.prototype,"editable",void 0),e([_e()],hi.prototype,"_receiverSchema",void 0),e([_e()],hi.prototype,"_senderSchema",void 0),e([_e()],hi.prototype,"_receiverPendingChanges",void 0),e([_e()],hi.prototype,"_senderPendingChanges",void 0),e([_e()],hi.prototype,"_loading",void 0),e([_e()],hi.prototype,"_saving",void 0),e([_e()],hi.prototype,"_error",void 0),e([_e()],hi.prototype,"_validationErrors",void 0),e([_e()],hi.prototype,"_senderValidationErrors",void 0),e([_e()],hi.prototype,"_profiles",void 0),e([_e()],hi.prototype,"_activeProfileId",void 0),e([_e()],hi.prototype,"_selectedProfileId",void 0),e([_e()],hi.prototype,"_testing",void 0),e([_e()],hi.prototype,"_activeKeypressTab",void 0),hi=e([we("hm-link-config")],hi);let _i=class extends oe{constructor(){super(...arguments),this.entryId="",this.interfaceId="",this.deviceAddress="",this._step="select-channel",this._device=null,this._selectedChannel="",this._selectedRole="sender",this._selectedPeer="",this._linkName="",this._linkableChannels=[],this._filteredChannels=[],this._searchQuery="",this._loading=!1,this._error=""}updated(e){(e.has("entryId")||e.has("deviceAddress"))&&this.entryId&&this.deviceAddress&&this._fetchDevice()}async _fetchDevice(){this._loading=!0;try{const e=await Ie(this.hass,this.entryId);this._device=e.find(e=>e.address===this.deviceAddress)??null}catch(e){this._error=Ee(e)}finally{this._loading=!1}}_l(e,t){return Bt(this.hass,e,t)}_getStepIndex(){switch(this._step){case"select-channel":return 0;case"select-peer":return 1;case"confirm":return 2}}_renderProgressSteps(){const e=this._getStepIndex();return O`${[1,2,3].map((t,i)=>O`
        ${i>0?O`<div class="progress-line ${i<e?"completed":""}"></div>`:j}
        <div class="progress-step ${i<e?"completed":i===e?"active":""}">
          <span class="progress-dot">${t}</span>
        </div>
      `)}`}_handleBack(){if("select-peer"===this._step)return this._step="select-channel",this._selectedPeer="",this._linkableChannels=[],this._filteredChannels=[],void(this._searchQuery="");"confirm"!==this._step?this._handleCancel():this._step="select-peer"}_handleCancel(){this.dispatchEvent(new CustomEvent("back",{bubbles:!0,composed:!0}))}_getLinkableChannels(){return this._device?this._device.channels.filter(e=>!e.address.endsWith(":0")&&e.paramset_keys.includes("LINK")):[]}_handleSelectChannel(e){this._selectedChannel=e}async _handleNextToSelectPeer(){this._selectedChannel&&(this._step="select-peer",await this._fetchLinkableChannels())}async _fetchLinkableChannels(){this._loading=!0,this._error="",this._linkableChannels=[],this._filteredChannels=[],this._searchQuery="";try{this._linkableChannels=await async function(e,t,i,s,a){return(await e.callWS({type:"homematicip_local/config/get_linkable_channels",entry_id:t,interface_id:i,channel_address:s,role:a})).channels}(this.hass,this.entryId,this.interfaceId,this._selectedChannel,this._selectedRole),this._filteredChannels=this._linkableChannels}catch(e){this._error=Ee(e)}finally{this._loading=!1}}async _handleRoleChange(e){this._selectedRole=e,this._selectedPeer="",await this._fetchLinkableChannels()}_handleSearchInput(e){const t=e.target.value.toLowerCase();this._searchQuery=t,this._filteredChannels=t?this._linkableChannels.filter(e=>e.address.toLowerCase().includes(t)||e.device_name.toLowerCase().includes(t)||e.device_model.toLowerCase().includes(t)||e.channel_type.toLowerCase().includes(t)||e.channel_name&&e.channel_name.toLowerCase().includes(t)):this._linkableChannels}_handleSelectPeer(e){this._selectedPeer=e}_handleNextToConfirm(){this._selectedPeer&&(this._linkName="",this._step="confirm")}async _handleCreate(){this._loading=!0;try{const e="sender"===this._selectedRole?this._selectedChannel:this._selectedPeer,t="sender"===this._selectedRole?this._selectedPeer:this._selectedChannel;await async function(e,t,i,s,a){return e.callWS({type:"homematicip_local/config/add_link",entry_id:t,sender_channel_address:i,receiver_channel_address:s,...a&&{name:a}})}(this.hass,this.entryId,e,t,this._linkName||void 0),qt(this,{message:this._l("add_link.create_success")}),this.dispatchEvent(new CustomEvent("link-created",{bubbles:!0,composed:!0}))}catch{qt(this,{message:this._l("add_link.create_failed")})}finally{this._loading=!1}}render(){return this._loading&&!this._device?O`<div class="loading">${this._l("common.loading")}</div>`:O`
      <ha-icon-button
        class="back-button"
        .path=${"M20,11V13H8L13.5,18.5L12.08,19.92L4.16,12L12.08,4.08L13.5,5.5L8,11H20Z"}
        @click=${this._handleBack}
        .label=${this._l("select-channel"===this._step?"common.back":"add_link.back")}
      ></ha-icon-button>

      <div class="wizard-header">
        <h2>${this._l("add_link.title")}</h2>
        <div class="wizard-progress">${this._renderProgressSteps()}</div>
      </div>

      ${this._error?O`<div class="error">${this._error}</div>`:j}
      ${"select-channel"===this._step?this._renderStepChannel():"select-peer"===this._step?this._renderStepPeer():this._renderStepConfirm()}
    `}_renderStepChannel(){const e=this._getLinkableChannels();return O`
      <div class="wizard-step">
        <div class="step-indicator">${this._l("add_link.step_channel")}</div>
        <div class="step-description">${this._l("add_link.select_channel")}</div>

        <div class="radio-list">
          ${0===e.length?O`<div class="empty-state">${this._l("add_link.no_compatible")}</div>`:e.map(e=>{const t=this._selectedChannel===e.address,i=e.address.split(":").pop()??"",s=e.channel_name&&e.channel_name!==e.channel_type_label;return O`
                  <div
                    class="radio-option ${t?"selected":""}"
                    role="radio"
                    tabindex="0"
                    aria-checked=${t}
                    @click=${()=>this._handleSelectChannel(e.address)}
                    @keydown=${t=>{"Enter"!==t.key&&" "!==t.key||(t.preventDefault(),this._handleSelectChannel(e.address))}}
                  >
                    <ha-icon
                      class="radio-indicator"
                      .icon=${t?"mdi:radiobox-marked":"mdi:radiobox-blank"}
                    ></ha-icon>
                    <div class="radio-content">
                      <div class="radio-title">
                        ${s?e.channel_name:`${e.channel_type_label} :${i}`}
                      </div>
                      <div class="radio-subtitle">
                        ${s?`${e.channel_type_label} · `:""}${e.address}
                      </div>
                    </div>
                  </div>
                `})}
        </div>

        ${e.length>0?O`
              <div class="wizard-actions">
                <ha-button
                  raised
                  .disabled=${!this._selectedChannel}
                  @click=${this._handleNextToSelectPeer}
                >
                  ${this._l("add_link.next")}
                  <ha-icon slot="trailingIcon" .icon=${"mdi:chevron-right"}></ha-icon>
                </ha-button>
              </div>
            `:j}
      </div>
    `}_renderStepPeer(){return O`
      <div class="wizard-step">
        <div class="step-indicator">${this._l("add_link.step_peer")}</div>

        <div class="role-selector">
          <span class="role-label">${this._l("add_link.select_role")}</span>
          <div class="role-buttons">
            <ha-button
              .raised=${"sender"===this._selectedRole}
              .outlined=${"sender"!==this._selectedRole}
              @click=${()=>this._handleRoleChange("sender")}
            >
              ${this._l("add_link.role_sender")}
            </ha-button>
            <ha-button
              .raised=${"receiver"===this._selectedRole}
              .outlined=${"receiver"!==this._selectedRole}
              @click=${()=>this._handleRoleChange("receiver")}
            >
              ${this._l("add_link.role_receiver")}
            </ha-button>
          </div>
        </div>

        ${this._loading?O`<div class="loading">${this._l("common.loading")}</div>`:O`
              <div class="search-box">
                <input
                  type="text"
                  .value=${this._searchQuery}
                  @input=${this._handleSearchInput}
                  placeholder="${this._l("add_link.search_devices")}"
                  aria-label="${this._l("add_link.search_devices")}"
                />
              </div>

              <div class="radio-list">
                ${0===this._filteredChannels.length?O`<div class="empty-state">${this._l("add_link.no_compatible")}</div>`:this._filteredChannels.map(e=>{const t=this._selectedPeer===e.address,i=e.address.split(":").pop()??"";return O`
                        <div
                          class="radio-option ${t?"selected":""}"
                          role="radio"
                          tabindex="0"
                          aria-checked=${t}
                          @click=${()=>this._handleSelectPeer(e.address)}
                          @keydown=${t=>{"Enter"!==t.key&&" "!==t.key||(t.preventDefault(),this._handleSelectPeer(e.address))}}
                        >
                          <ha-icon
                            class="radio-indicator"
                            .icon=${t?"mdi:radiobox-marked":"mdi:radiobox-blank"}
                          ></ha-icon>
                          <div class="radio-content">
                            <div class="radio-title">
                              ${e.channel_name&&e.channel_name!==e.channel_type_label?e.channel_name:`${e.channel_type_label} :${i}`}
                              — ${e.device_name}
                            </div>
                            <div class="radio-subtitle">${e.device_model} · ${e.address}</div>
                          </div>
                        </div>
                      `})}
              </div>

              ${this._filteredChannels.length>0?O`
                    <div class="wizard-actions">
                      <ha-button outlined @click=${this._handleCancel}>
                        ${this._l("common.cancel")}
                      </ha-button>
                      <ha-button
                        raised
                        .disabled=${!this._selectedPeer}
                        @click=${this._handleNextToConfirm}
                      >
                        ${this._l("add_link.next")}
                        <ha-icon slot="trailingIcon" .icon=${"mdi:chevron-right"}></ha-icon>
                      </ha-button>
                    </div>
                  `:j}
            `}
      </div>
    `}_renderStepConfirm(){const e="sender"===this._selectedRole?this._selectedChannel:this._selectedPeer,t="sender"===this._selectedRole?this._selectedPeer:this._selectedChannel,i=this._resolveName(e),s=this._resolveName(t);return O`
      <div class="wizard-step">
        <div class="step-indicator">${this._l("add_link.step_confirm")}</div>

        <div class="link-summary">
          <div class="link-endpoint">
            <div class="link-endpoint-label">${this._l("link_config.sender")}</div>
            <div class="link-endpoint-name">${i}</div>
            <div class="link-endpoint-address">${e}</div>
          </div>

          <ha-icon class="link-direction-arrow" .icon=${"mdi:arrow-right"}></ha-icon>

          <div class="link-endpoint">
            <div class="link-endpoint-label">${this._l("link_config.receiver")}</div>
            <div class="link-endpoint-name">${s}</div>
            <div class="link-endpoint-address">${t}</div>
          </div>
        </div>

        <div class="name-input">
          <label for="link-name">${this._l("add_link.link_name")}</label>
          <input
            id="link-name"
            type="text"
            .value=${this._linkName}
            @input=${e=>{this._linkName=e.target.value}}
            placeholder="${e} -> ${t}"
          />
        </div>

        <div class="wizard-actions">
          <ha-button outlined @click=${this._handleCancel}> ${this._l("common.cancel")} </ha-button>
          <ha-button raised .disabled=${this._loading} @click=${this._handleCreate}>
            ${this._l(this._loading?"common.loading":"add_link.create")}
          </ha-button>
        </div>
      </div>
    `}_resolveName(e){const t=e.split(":").pop()??"";if(this._device&&e.startsWith(this.deviceAddress)){const i=this._device.channels.find(t=>t.address===e);return`${i?.channel_name&&i.channel_name!==i.channel_type_label?i.channel_name:`${i?.channel_type_label||"?"} :${t}`} — ${this._device.name}`}const i=this._linkableChannels.find(t=>t.address===e);return i?`${i.channel_name&&i.channel_name!==i.channel_type_label?i.channel_name:`${i.channel_type_label} :${t}`} — ${i.device_name}`:e}static{this.styles=[Se,n`
      .wizard-header {
        margin-bottom: 16px;
      }

      .wizard-header h2 {
        margin: 8px 0 4px;
        font-size: 20px;
        font-weight: 400;
      }

      .wizard-progress {
        display: flex;
        align-items: center;
        gap: 0;
        margin-top: 12px;
        margin-bottom: 8px;
      }

      .progress-step {
        display: flex;
        align-items: center;
        justify-content: center;
      }

      .progress-dot {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 13px;
        font-weight: 500;
        border: 2px solid var(--divider-color, #e0e0e0);
        background: var(--card-background-color, #fff);
        color: var(--secondary-text-color);
        transition: all 0.2s;
      }

      .progress-step.active .progress-dot {
        border-color: var(--primary-color, #03a9f4);
        background: var(--primary-color, #03a9f4);
        color: #fff;
      }

      .progress-step.completed .progress-dot {
        border-color: var(--primary-color, #03a9f4);
        background: var(--primary-color, #03a9f4);
        color: #fff;
      }

      .progress-line {
        flex: 1;
        height: 2px;
        background: var(--divider-color, #e0e0e0);
        transition: background 0.2s;
      }

      .progress-line.completed {
        background: var(--primary-color, #03a9f4);
      }

      .wizard-step {
        padding: 0;
      }

      .step-indicator {
        font-size: 13px;
        color: var(--secondary-text-color);
        margin-bottom: 4px;
        font-weight: 500;
      }

      .step-description {
        font-size: 14px;
        margin-bottom: 16px;
      }

      .role-selector {
        margin-bottom: 16px;
      }

      .role-label {
        font-size: 14px;
        display: block;
        margin-bottom: 8px;
      }

      .role-buttons {
        display: flex;
        gap: 8px;
      }

      .role-buttons ha-button {
        flex: 1;
      }

      .search-box {
        margin-bottom: 12px;
      }

      .search-box input {
        width: 100%;
        box-sizing: border-box;
        padding: 10px 12px;
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 4px;
        font-size: 14px;
        font-family: inherit;
        background: var(--primary-background-color);
        color: var(--primary-text-color);
      }

      .search-box input:focus {
        outline: none;
        border-color: var(--primary-color, #03a9f4);
      }

      .radio-list {
        display: flex;
        flex-direction: column;
        gap: 8px;
        max-height: 400px;
        overflow-y: auto;
      }

      .radio-option {
        display: flex;
        align-items: center;
        padding: 12px;
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 8px;
        cursor: pointer;
        transition: border-color 0.15s;
      }

      .radio-option:hover,
      .radio-option:focus-visible {
        border-color: var(--primary-color, #03a9f4);
      }

      .radio-option:focus-visible {
        outline: 2px solid var(--primary-color, #03a9f4);
        outline-offset: -2px;
      }

      .radio-option.selected {
        border-color: var(--primary-color, #03a9f4);
        background: rgba(3, 169, 244, 0.05);
      }

      .radio-option .radio-indicator {
        margin-right: 4px;
        flex-shrink: 0;
        color: var(--secondary-text-color);
        --ha-icon-display-size: 20px;
      }

      .radio-option.selected .radio-indicator {
        color: var(--primary-color, #03a9f4);
      }

      .radio-content {
        min-width: 0;
      }

      .radio-title {
        font-size: 14px;
        font-weight: 500;
      }

      .radio-subtitle {
        font-size: 12px;
        color: var(--secondary-text-color);
        margin-top: 2px;
        font-family: monospace;
      }

      .link-summary {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 16px;
        padding: 24px;
        background: var(--secondary-background-color, #fafafa);
        border-radius: 8px;
        margin-bottom: 16px;
      }

      .link-endpoint {
        text-align: center;
      }

      .link-endpoint-label {
        font-size: 11px;
        text-transform: uppercase;
        color: var(--secondary-text-color);
        font-weight: 500;
        margin-bottom: 4px;
      }

      .link-endpoint-address {
        font-family: monospace;
        font-size: 15px;
        font-weight: 500;
      }

      .link-endpoint-name {
        font-size: 13px;
        color: var(--secondary-text-color);
        margin-top: 2px;
      }

      .link-direction-arrow {
        --ha-icon-display-size: 28px;
        color: var(--primary-color, #03a9f4);
      }

      .name-input {
        margin-bottom: 16px;
      }

      .name-input label {
        display: block;
        font-size: 14px;
        margin-bottom: 6px;
        color: var(--secondary-text-color);
      }

      .name-input input {
        width: 100%;
        box-sizing: border-box;
        padding: 10px 12px;
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 4px;
        font-size: 14px;
        font-family: inherit;
        background: var(--primary-background-color);
        color: var(--primary-text-color);
      }

      .name-input input:focus {
        outline: none;
        border-color: var(--primary-color, #03a9f4);
      }

      .wizard-actions {
        display: flex;
        justify-content: flex-end;
        gap: 8px;
        margin-top: 16px;
        padding-top: 16px;
        border-top: 1px solid var(--divider-color, #e0e0e0);
      }

      @media (max-width: 600px) {
        .role-buttons {
          flex-direction: column;
        }

        .link-summary {
          padding: 16px;
        }
      }
    `]}};function pi(e){return t=>(customElements.get(e)||customElements.define(e,t),t)}e([he({attribute:!1})],_i.prototype,"hass",void 0),e([he()],_i.prototype,"entryId",void 0),e([he()],_i.prototype,"interfaceId",void 0),e([he()],_i.prototype,"deviceAddress",void 0),e([_e()],_i.prototype,"_step",void 0),e([_e()],_i.prototype,"_device",void 0),e([_e()],_i.prototype,"_selectedChannel",void 0),e([_e()],_i.prototype,"_selectedRole",void 0),e([_e()],_i.prototype,"_selectedPeer",void 0),e([_e()],_i.prototype,"_linkName",void 0),e([_e()],_i.prototype,"_linkableChannels",void 0),e([_e()],_i.prototype,"_filteredChannels",void 0),e([_e()],_i.prototype,"_searchQuery",void 0),e([_e()],_i.prototype,"_loading",void 0),e([_e()],_i.prototype,"_error",void 0),_i=e([we("hm-add-link")],_i);const ui=(e,t,i)=>{const s=new Map;for(let a=t;a<=i;a++)s.set(e[a],a);return s},vi=pe(class extends ue{constructor(e){if(super(e),2!==e.type)throw Error("repeat() can only be used in text expressions")}dt(e,t,i){let s;void 0===i?i=t:void 0!==t&&(s=t);const a=[],r=[];let n=0;for(const t of e)a[n]=s?s(t,n):n,r[n]=i(t,n),n++;return{values:r,keys:a}}render(e,t,i){return this.dt(e,t,i).values}update(e,[t,i,s]){const a=(e=>e._$AH)(e),{values:r,keys:n}=this.dt(t,i,s);if(!Array.isArray(a))return this.ut=n,r;const o=this.ut??=[],l=[];let d,c,h=0,_=a.length-1,p=0,u=r.length-1;for(;h<=_&&p<=u;)if(null===a[h])h++;else if(null===a[_])_--;else if(o[h]===n[p])l[p]=be(a[h],r[p]),h++,p++;else if(o[_]===n[u])l[u]=be(a[_],r[u]),_--,u--;else if(o[h]===n[u])l[u]=be(a[h],r[u]),fe(e,l[u+1],a[h]),h++,u--;else if(o[_]===n[p])l[p]=be(a[_],r[p]),fe(e,a[h],a[_]),_--,p++;else if(void 0===d&&(d=ui(n,p,u),c=ui(o,h,_)),d.has(o[h]))if(d.has(o[_])){const t=c.get(n[p]),i=void 0!==t?a[t]:null;if(null===i){const t=fe(e,a[h]);be(t,r[p]),l[p]=t}else l[p]=be(i,r[p]),fe(e,a[h],i),a[t]=null;p++}else ke(a[_]),_--;else ke(a[h]),h++;for(;p<=u;){const t=fe(e,l[u+1]);be(t,r[p]),l[p++]=t}for(;h<=_;){const e=a[h++];null!==e&&ke(e)}return this.ut=n,xe(e,l),H}}),mi=n`
  :host {
    display: block;
  }

  .schedule-container {
    display: grid;
    grid-template-columns: auto repeat(7, minmax(0, 1fr));
    grid-template-rows: auto 1fr;
    gap: 8px;
    min-height: 400px;
    overflow: hidden;
    width: 100%;
    box-sizing: border-box;
  }

  .time-axis-header {
    /* Empty cell in row 1, col 1 - height matches weekday headers */
  }

  .time-axis-labels {
    position: relative;
    border-right: 2px solid var(--divider-color);
    min-width: 50px;
  }

  .time-label {
    position: absolute;
    right: 8px;
    transform: translateY(-50%);
    font-size: 11px;
    color: var(--secondary-text-color);
    white-space: nowrap;
  }

  .schedule-content {
    grid-column: 2 / -1;
    display: grid;
    grid-template-columns: repeat(7, minmax(0, 1fr));
    gap: 8px;
    position: relative;
    min-height: 300px;
  }

  .current-time-indicator {
    position: absolute;
    left: 0;
    right: 0;
    height: 2px;
    background-color: var(--error-color, #ff0000);
    border-top: 2px dashed var(--error-color, #ff0000);
    pointer-events: none;
    z-index: 10;
    transform: translateY(-50%);
    box-shadow: 0 0 4px rgba(255, 0, 0, 0.5);
    will-change: top;
  }

  .current-time-indicator::before {
    content: "";
    position: absolute;
    left: -6px;
    top: 50%;
    transform: translateY(-50%);
    width: 8px;
    height: 8px;
    background-color: var(--error-color, #ff0000);
    border-radius: 50%;
    box-shadow: 0 0 4px rgba(255, 0, 0, 0.7);
  }

  .weekday-header {
    padding: 4px 8px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4px;
    background-color: var(--primary-color);
    color: var(--text-primary-color);
    border: 1px solid var(--divider-color);
    border-radius: 4px;
    overflow: hidden;
    min-width: 0;
  }

  .weekday-label {
    font-weight: 500;
    font-size: 14px;
  }

  .weekday-actions {
    display: flex;
    gap: 2px;
    flex-shrink: 1;
    min-width: 0;
  }

  .weekday-actions ha-icon-button {
    --ha-icon-button-size: 28px;
    --ha-icon-button-icon-size: 16px;
    color: var(--text-primary-color, #fff);
    opacity: 0.7;
    flex-shrink: 0;
  }

  .weekday-actions ha-icon-button:hover {
    opacity: 1;
  }

  .copy-btn.active {
    opacity: 1;
    animation: pulse 1s ease-in-out;
    will-change: transform;
  }

  @keyframes pulse {
    0%,
    100% {
      transform: scale(1);
    }
    50% {
      transform: scale(1.1);
    }
  }

  ha-icon-button[disabled] {
    opacity: 0.5;
  }

  .time-blocks {
    flex: 1;
    display: flex;
    flex-direction: column;
    position: relative;
    overflow: visible;
    border: 1px solid var(--divider-color);
    border-radius: 4px;
  }

  .time-blocks.editable {
    cursor: pointer;
    will-change: transform, box-shadow;
  }

  .time-blocks.editable:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
  }

  .time-blocks.editable:focus-visible {
    outline: 2px solid var(--primary-color, #03a9f4);
    outline-offset: 2px;
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
  }

  .time-block {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-size: 12px;
    font-weight: 500;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
    transition: opacity 0.2s;
    cursor: pointer;
  }

  .time-block.base-temp-block {
    color: var(--secondary-text-color, #666);
    text-shadow: none;
    border-top: 1px dashed var(--divider-color, #ccc);
  }

  .time-block.base-temp-block:first-child {
    border-top: none;
  }

  .time-block:hover {
    opacity: 0.9;
  }

  .time-block:hover .time-block-tooltip {
    opacity: 1;
    visibility: visible;
  }

  .temperature {
    user-select: none;
    position: relative;
    z-index: 1;
  }

  /* Active block highlighting */
  .time-block.active {
    box-shadow:
      inset 0 0 0 3px rgba(255, 255, 255, 0.9),
      0 0 20px rgba(255, 255, 255, 0.6),
      0 0 30px rgba(255, 255, 255, 0.4);
    animation: pulse-glow 2s ease-in-out infinite;
    z-index: 10;
    will-change: box-shadow;
  }

  @keyframes pulse-glow {
    0%,
    100% {
      box-shadow:
        inset 0 0 0 3px rgba(255, 255, 255, 0.9),
        0 0 15px rgba(255, 255, 255, 0.5),
        0 0 25px rgba(255, 255, 255, 0.3);
    }
    50% {
      box-shadow:
        inset 0 0 0 3px rgba(255, 255, 255, 1),
        0 0 25px rgba(255, 255, 255, 0.8),
        0 0 40px rgba(255, 255, 255, 0.6);
    }
  }

  /* Tooltip styling */
  .time-block-tooltip {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    background-color: rgba(0, 0, 0, 0.95);
    color: white;
    padding: 6px 10px;
    border-radius: 4px;
    font-size: 10px;
    white-space: nowrap;
    opacity: 0;
    visibility: hidden;
    transition:
      opacity 0.2s,
      visibility 0.2s;
    z-index: 1000;
    pointer-events: none;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.4);
    min-width: 80px;
  }

  .tooltip-time {
    font-weight: 500;
    margin-bottom: 2px;
    text-align: center;
    font-size: 10px;
    line-height: 1.2;
  }

  .tooltip-temp {
    text-align: center;
    font-size: 11px;
    font-weight: 600;
    line-height: 1.2;
  }

  .hint {
    margin-top: 12px;
    text-align: center;
    font-size: 12px;
    color: var(--secondary-text-color);
  }

  /* Mobile single-day view */
  .mobile-day-nav {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 4px 0;
    margin-bottom: 8px;
    background-color: var(--primary-color);
    color: var(--text-primary-color);
    border-radius: 4px;
  }

  .mobile-day-nav ha-icon-button {
    color: var(--text-primary-color, #fff);
    --ha-icon-button-size: 40px;
    --ha-icon-button-icon-size: 24px;
  }

  .mobile-day-name {
    font-size: 18px;
    font-weight: 500;
    min-width: 120px;
    text-align: center;
    user-select: none;
  }

  .mobile-schedule-container {
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 8px;
    min-height: 400px;
    touch-action: pan-y;
  }

  .mobile-day-content {
    position: relative;
    display: flex;
    flex-direction: column;
    min-height: 400px;
  }

  .mobile-day-content .time-blocks {
    flex: 1;
  }

  .mobile-day-content .time-block {
    font-size: 14px;
    min-height: 24px;
  }

  .mobile-day-content .temperature {
    font-size: 14px;
  }

  .mobile-day-actions {
    display: flex;
    justify-content: center;
    gap: 16px;
    margin-top: 8px;
    padding: 4px 0;
  }

  .mobile-day-actions ha-icon-button {
    --ha-icon-button-size: 44px;
    --ha-icon-button-icon-size: 22px;
    color: var(--primary-color);
  }

  .mobile-day-actions .copy-btn.active {
    color: var(--accent-color, var(--primary-color));
    opacity: 1;
    animation: pulse 1s ease-in-out;
  }

  /* Mobile Optimization */
  @media (max-width: 768px) {
    .schedule-container {
      gap: 4px;
      min-height: 350px;
    }

    .time-axis-labels {
      min-width: 40px;
    }

    .time-label {
      font-size: 10px;
      right: 4px;
    }

    .schedule-content {
      gap: 4px;
    }

    .weekday-header {
      padding: 6px 4px;
    }

    .weekday-label {
      font-size: 12px;
    }

    .weekday-actions {
      gap: 0px;
    }

    .weekday-actions ha-icon-button {
      --ha-icon-button-size: 36px;
      --ha-icon-button-icon-size: 18px;
      min-width: 44px;
      min-height: 44px;
    }

    .temperature {
      font-size: 11px;
    }

    .time-block-tooltip {
      font-size: 11px;
      padding: 8px 12px;
    }

    .hint {
      font-size: 14px;
    }
  }

  /* Small mobile devices (portrait phones) */
  @media (max-width: 480px) {
    .schedule-container {
      gap: 2px;
      min-height: 300px;
    }

    .time-axis-labels {
      min-width: 35px;
    }

    .time-label {
      font-size: 9px;
      right: 2px;
    }

    .schedule-content {
      gap: 2px;
    }

    .weekday-header {
      padding: 4px 2px;
    }

    .weekday-label {
      font-size: 11px;
    }

    .weekday-actions ha-icon-button {
      --ha-icon-button-size: 32px;
      --ha-icon-button-icon-size: 16px;
      min-width: 44px;
      min-height: 44px;
    }

    .temperature {
      font-size: 10px;
    }
  }

  /* Touch-specific optimizations */
  @media (hover: none) and (pointer: coarse) {
    .time-blocks.editable:hover {
      transform: none;
      box-shadow: none;
    }

    .time-blocks.editable:active {
      transform: scale(0.98);
      box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
    }

    .time-block:hover {
      opacity: 1;
    }

    .time-block:active {
      opacity: 0.85;
    }

    /* Show tooltip on tap instead of hover */
    .time-block:active .time-block-tooltip {
      opacity: 1;
      visibility: visible;
    }
  }
`;var gi=function(e,t,i,s){var a,r=arguments.length,n=r<3?t:null===s?s=Object.getOwnPropertyDescriptor(t,i):s;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(e,t,i,s);else for(var o=e.length-1;o>=0;o--)(a=e[o])&&(n=(r<3?a(n):r>3?a(t,i,n):a(t,i))||n);return r>3&&n&&Object.defineProperty(t,i,n),n};let fi=class extends oe{constructor(){super(...arguments),this.editable=!1,this.showTemperature=!0,this.showGradient=!1,this.temperatureUnit="°C",this.hourFormat="24",this.editorOpen=!1,this._currentTimePercent=0,this._currentTimeMinutes=0,this._isMobile=!1,this._mobileSelectedDayIndex=0,this._mediaHandler=e=>{this._isMobile=e.matches},this._touchStartX=0,this._touchStartY=0}connectedCallback(){super.connectedCallback(),this._updateCurrentTime(),this._timeUpdateInterval=window.setInterval(()=>{this._updateCurrentTime()},6e4),this._mediaQuery=window.matchMedia("(max-width: 600px)"),this._isMobile=this._mediaQuery.matches,this._mediaQuery.addEventListener("change",this._mediaHandler),this._initMobileSelectedDay()}disconnectedCallback(){super.disconnectedCallback(),void 0!==this._timeUpdateInterval&&(clearInterval(this._timeUpdateInterval),this._timeUpdateInterval=void 0),this._mediaQuery&&(this._mediaQuery.removeEventListener("change",this._mediaHandler),this._mediaQuery=void 0)}willUpdate(e){super.willUpdate(e)}_updateCurrentTime(){const e=new Date,t=60*e.getHours()+e.getMinutes();this._currentTimePercent=t/1440*100,this._currentTimeMinutes=t;const i=e.getDay();this._currentWeekday=["SUNDAY","MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY"][i]}_isBlockActive(e,t){return!(!this._currentWeekday||this._currentWeekday!==e)&&this._currentTimeMinutes>=t.startMinutes&&this._currentTimeMinutes<t.endMinutes}_getTimeLabels(){const e=[];for(let t=0;t<=24;t+=3){const i=`${t.toString().padStart(2,"0")}:00`;e.push({hour:t,label:dt(i,this.hourFormat),position:t/24*100})}return e}_formatTimeDisplay(e){return dt(e,this.hourFormat)}_getBaseTemperature(e){if(this.scheduleData){const t=this.scheduleData[e];if(t){const{baseTemperature:e}=_t(t);return e}}return 20}_getParsedBlocks(e){if(this.scheduleData){const t=this.scheduleData[e];if(!t)return[];const{blocks:i}=_t(t);return i}return[]}_getWeekdayLabel(e){return this.translations?.weekdayShortLabels[e]??e.slice(0,2)}_handleWeekdayClick(e){this.editable&&this.dispatchEvent(new CustomEvent("weekday-click",{detail:{weekday:e},bubbles:!0,composed:!0}))}_handleCopy(e,t){t.stopPropagation(),this.dispatchEvent(new CustomEvent("copy-schedule",{detail:{weekday:e},bubbles:!0,composed:!0}))}_handlePaste(e,t){t.stopPropagation(),this.dispatchEvent(new CustomEvent("paste-schedule",{detail:{weekday:e},bubbles:!0,composed:!0}))}_initMobileSelectedDay(){const e=(new Date).getDay();this._mobileSelectedDayIndex=0===e?6:e-1}_mobilePrevDay(){this._mobileSelectedDayIndex=(this._mobileSelectedDayIndex-1+tt.length)%tt.length}_mobileNextDay(){this._mobileSelectedDayIndex=(this._mobileSelectedDayIndex+1)%tt.length}_getWeekdayLongLabel(e){return this.translations?.weekdayLongLabels?.[e]??e.charAt(0)+e.slice(1).toLowerCase()}_handleTouchStart(e){this._touchStartX=e.touches[0].clientX,this._touchStartY=e.touches[0].clientY}_handleTouchEnd(e){const t=e.changedTouches[0].clientX-this._touchStartX,i=e.changedTouches[0].clientY-this._touchStartY;Math.abs(t)>50&&Math.abs(t)>1.5*Math.abs(i)&&(t<0?this._mobileNextDay():this._mobilePrevDay())}_renderTimeBlocks(e){const t=this._getParsedBlocks(e),i=this._getBaseTemperature(e),s=vt(t,i);return O`
      <div
        class="time-blocks ${this.editable?"editable":""}"
        tabindex=${this.editable?"0":"-1"}
        role=${this.editable?"button":"presentation"}
        aria-label=${this._getWeekdayLabel(e)}
        @click=${()=>this._handleWeekdayClick(e)}
        @keydown=${t=>{"Enter"!==t.key&&" "!==t.key||(t.preventDefault(),this._handleWeekdayClick(e))}}
      >
        ${vi(s,e=>`${e.slot}-${e.startMinutes}-${this.currentProfile}`,(a,r)=>{const n=this._isBlockActive(e,a),o=a.temperature===i&&!t.some(e=>e.startMinutes===a.startMinutes&&e.endMinutes===a.endMinutes);let l;if(o)l="background-color: var(--secondary-background-color, #e0e0e0);";else if(this.showGradient){l=`background: ${function(e,t,i){const s=ct(e);return null===t&&null===i?s:null!==t&&null===i?`linear-gradient(to bottom, ${ct(t)}, ${s})`:null===t&&null!==i?`linear-gradient(to bottom, ${s}, ${ct(i)})`:`linear-gradient(to bottom, ${ct(t)}, ${s} 50%, ${ct(i)})`}(a.temperature,r>0?s[r-1].temperature:null,r<s.length-1?s[r+1].temperature:null)};`}else l=`background-color: ${ct(a.temperature)};`;return O`
              <div
                class="time-block ${n?"active":""} ${o?"base-temp-block":""}"
                style="
                    height: ${(a.endMinutes-a.startMinutes)/1440*100}%;
                    ${l}
                  "
              >
                ${this.showTemperature?O`<span class="temperature">${a.temperature.toFixed(1)}°</span>`:""}
                <div class="time-block-tooltip">
                  <div class="tooltip-time">
                    ${this._formatTimeDisplay(a.startTime)} -
                    ${this._formatTimeDisplay(a.endTime)}
                  </div>
                  <div class="tooltip-temp">
                    ${function(e,t="°C"){return`${e.toFixed(1)}${t}`}(a.temperature,this.temperatureUnit)}
                  </div>
                </div>
              </div>
            `})}
      </div>
    `}_renderMobile(){const e=tt[this._mobileSelectedDayIndex],t=this.copiedWeekday===e;return O`
      <div class="mobile-day-nav">
        <ha-icon-button
          .path=${"M15.41,16.58L10.83,12L15.41,7.41L14,6L8,12L14,18L15.41,16.58Z"}
          @click=${()=>this._mobilePrevDay()}
          .label=${this.translations?.previousDay??"Previous day"}
        ></ha-icon-button>
        <span class="mobile-day-name">${this._getWeekdayLongLabel(e)}</span>
        <ha-icon-button
          .path=${"M8.59,16.58L13.17,12L8.59,7.41L10,6L16,12L10,18L8.59,16.58Z"}
          @click=${()=>this._mobileNextDay()}
          .label=${this.translations?.nextDay??"Next day"}
        ></ha-icon-button>
      </div>

      <div
        class="mobile-schedule-container"
        @touchstart=${e=>this._handleTouchStart(e)}
        @touchend=${e=>this._handleTouchEnd(e)}
      >
        <div class="time-axis-labels">
          ${vi(this._getTimeLabels(),e=>e.hour,e=>O`
              <div class="time-label" style="top: ${e.position}%">${e.label}</div>
            `)}
        </div>

        <div class="mobile-day-content">
          ${this._renderTimeBlocks(e)}

          <!-- Current time indicator line (hidden when editor is open) -->
          ${this.editorOpen||this._currentWeekday!==e?"":O`<div
                class="current-time-indicator"
                style="top: ${this._currentTimePercent}%"
              ></div>`}
        </div>
      </div>

      ${this.editable?O`
            <div class="mobile-day-actions">
              <ha-icon-button
                class="copy-btn ${t?"active":""}"
                .path=${"M19,21H8V7H19M19,5H8A2,2 0 0,0 6,7V21A2,2 0 0,0 8,23H19A2,2 0 0,0 21,21V7A2,2 0 0,0 19,5M16,1H4A2,2 0 0,0 2,3V17H4V3H16V1Z"}
                @click=${t=>this._handleCopy(e,t)}
                .label=${this.translations?.copySchedule??""}
              ></ha-icon-button>
              <ha-icon-button
                class="paste-btn"
                .path=${"M19,20H5V4H7V7H17V4H19M12,2A1,1 0 0,1 13,3A1,1 0 0,1 12,4A1,1 0 0,1 11,3A1,1 0 0,1 12,2M19,2H14.82C14.4,0.84 13.3,0 12,0C10.7,0 9.6,0.84 9.18,2H5A2,2 0 0,0 3,4V20A2,2 0 0,0 5,22H19A2,2 0 0,0 21,20V4A2,2 0 0,0 19,2Z"}
                @click=${t=>this._handlePaste(e,t)}
                .label=${this.translations?.pasteSchedule??""}
                .disabled=${!this.copiedWeekday}
              ></ha-icon-button>
            </div>
          `:""}
      ${this.editable?O`<div class="hint">${this.translations?.clickToEdit??""}</div>`:""}
    `}_renderDesktop(){return O`
      <div class="schedule-container">
        <!-- Empty cell for time-axis header alignment -->
        <div class="time-axis-header"></div>

        <!-- Weekday headers -->
        ${vi(tt,e=>`header-${e}`,e=>{const t=this.copiedWeekday===e;return O`
              <div class="weekday-header">
                <div class="weekday-label">${this._getWeekdayLabel(e)}</div>
                ${this.editable?O`
                      <div class="weekday-actions">
                        <ha-icon-button
                          class="copy-btn ${t?"active":""}"
                          .path=${"M19,21H8V7H19M19,5H8A2,2 0 0,0 6,7V21A2,2 0 0,0 8,23H19A2,2 0 0,0 21,21V7A2,2 0 0,0 19,5M16,1H4A2,2 0 0,0 2,3V17H4V3H16V1Z"}
                          @click=${t=>this._handleCopy(e,t)}
                          .label=${this.translations?.copySchedule??""}
                        ></ha-icon-button>
                        <ha-icon-button
                          class="paste-btn"
                          .path=${"M19,20H5V4H7V7H17V4H19M12,2A1,1 0 0,1 13,3A1,1 0 0,1 12,4A1,1 0 0,1 11,3A1,1 0 0,1 12,2M19,2H14.82C14.4,0.84 13.3,0 12,0C10.7,0 9.6,0.84 9.18,2H5A2,2 0 0,0 3,4V20A2,2 0 0,0 5,22H19A2,2 0 0,0 21,20V4A2,2 0 0,0 19,2Z"}
                          @click=${t=>this._handlePaste(e,t)}
                          .label=${this.translations?.pasteSchedule??""}
                          .disabled=${!this.copiedWeekday}
                        ></ha-icon-button>
                      </div>
                    `:""}
              </div>
            `})}

        <!-- Time axis labels -->
        <div class="time-axis-labels">
          ${vi(this._getTimeLabels(),e=>e.hour,e=>O`
              <div class="time-label" style="top: ${e.position}%">${e.label}</div>
            `)}
        </div>

        <!-- Time blocks content wrapper (for correct indicator positioning) -->
        <div class="schedule-content">
          ${vi(tt,e=>`${e}-${this.currentProfile}-${this.scheduleDataHash}`,e=>this._renderTimeBlocks(e))}

          <!-- Current time indicator line (hidden when editor is open) -->
          ${this.editorOpen?"":O`<div
                class="current-time-indicator"
                style="top: ${this._currentTimePercent}%"
              ></div>`}
        </div>
      </div>

      ${this.editable?O`<div class="hint">${this.translations?.clickToEdit??""}</div>`:""}
    `}render(){return this.scheduleData?this._isMobile?this._renderMobile():this._renderDesktop():O``}static{this.styles=mi}};gi([he({attribute:!1})],fi.prototype,"scheduleData",void 0),gi([he({type:Boolean})],fi.prototype,"editable",void 0),gi([he({type:Boolean})],fi.prototype,"showTemperature",void 0),gi([he({type:Boolean})],fi.prototype,"showGradient",void 0),gi([he({type:String})],fi.prototype,"temperatureUnit",void 0),gi([he({type:String})],fi.prototype,"hourFormat",void 0),gi([he({attribute:!1})],fi.prototype,"translations",void 0),gi([he({type:String})],fi.prototype,"copiedWeekday",void 0),gi([he({type:Boolean})],fi.prototype,"editorOpen",void 0),gi([he({type:String})],fi.prototype,"currentProfile",void 0),gi([he({type:String})],fi.prototype,"scheduleDataHash",void 0),gi([_e()],fi.prototype,"_currentTimePercent",void 0),gi([_e()],fi.prototype,"_currentTimeMinutes",void 0),gi([_e()],fi.prototype,"_currentWeekday",void 0),gi([_e()],fi.prototype,"_isMobile",void 0),gi([_e()],fi.prototype,"_mobileSelectedDayIndex",void 0),fi=gi([pi("hmip-schedule-grid")],fi);const bi=n`
  :host {
    display: block;
  }

  /* Dialog styles */
  ha-dialog {
    --ha-dialog-max-width: 90vw;
    --ha-dialog-max-height: 90vh;
  }

  .dialog-content {
    display: flex;
    flex-direction: column;
    gap: 16px;
    padding: 16px;
    overflow-y: auto;
    max-height: calc(90vh - 200px);
  }

  .weekday-tabs {
    display: flex;
    gap: 4px;
    flex-wrap: wrap;
    justify-content: center;
  }

  .weekday-tab {
    padding: 8px 12px;
    border: 1px solid var(--divider-color);
    border-radius: 4px;
    background-color: var(--card-background-color);
    color: var(--primary-text-color);
    font-size: 14px;
    cursor: pointer;
    transition:
      background-color 0.2s,
      border-color 0.2s;
    min-width: 40px;
    text-align: center;
  }

  .weekday-tab:hover {
    background-color: var(--divider-color);
  }

  .weekday-tab.active {
    background-color: var(--primary-color);
    color: var(--text-primary-color, #fff);
    border-color: var(--primary-color);
  }

  .weekday-tab:disabled {
    cursor: default;
    opacity: 0.6;
  }

  /* A dot marks the weekdays edited but not written back yet. */
  .weekday-tab.dirty::after {
    content: "";
    display: inline-block;
    width: 6px;
    height: 6px;
    margin-left: 6px;
    border-radius: 50%;
    vertical-align: middle;
    background-color: var(--warning-color, #ffa726);
  }

  .weekday-tab.dirty.active::after {
    background-color: var(--text-primary-color, #fff);
  }

  .discard-confirm {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .discard-days {
    margin-top: 4px;
    font-weight: 500;
  }

  .discard-btn {
    --ha-button-color: var(--error-color, #db4437);
  }

  .dialog-editor {
    flex: 1;
    min-height: 0;
  }

  .dialog-editor .editor {
    box-shadow: none;
    border: none;
    padding: 0;
  }

  .dialog-editor .editor-header {
    display: none;
  }

  .dialog-editor .editor-footer {
    display: flex;
  }

  /* Editor Styles */
  .editor {
    background-color: var(--card-background-color);
  }

  .editor-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 1px solid var(--divider-color);
  }

  .editor-header h3 {
    margin: 0;
    font-size: 20px;
    font-weight: 500;
  }

  .editor-actions {
    display: flex;
    gap: 4px;
    align-items: center;
  }

  .editor-actions ha-icon-button {
    --ha-icon-button-size: 36px;
    color: var(--secondary-text-color);
  }

  .editor-actions ha-icon-button[disabled] {
    opacity: 0.5;
  }

  ha-alert {
    margin: 12px 0;
  }

  .warnings-list {
    margin: 0;
    padding-left: 20px;
    list-style-type: disc;
  }

  .warning-item {
    font-size: 13px;
    line-height: 1.6;
    margin: 4px 0;
  }

  /* Base Temperature Section */
  .base-temperature-section {
    background-color: rgba(var(--rgb-primary-color, 3, 169, 244), 0.1);
    border: 1px solid var(--divider-color);
    border-radius: 4px;
    padding: 12px;
    margin: 12px 0;
  }

  .base-temperature-header {
    display: flex;
    flex-direction: column;
    gap: 4px;
    margin-bottom: 8px;
  }

  .base-temp-label {
    font-weight: 500;
    font-size: 14px;
    color: var(--primary-text-color);
  }

  .base-temp-description {
    font-size: 12px;
    color: var(--secondary-text-color);
  }

  .base-temperature-input {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .base-temp-input {
    width: 80px;
    font-weight: 500;
  }

  .editor-content-label {
    font-weight: 500;
    font-size: 14px;
    color: var(--primary-text-color);
    margin: 16px 0 8px 0;
    padding-left: 8px;
  }

  .editor-content {
    max-height: 500px;
    overflow-y: auto;
  }

  .time-block-header {
    display: grid;
    grid-template-columns: minmax(80px, 100px) minmax(80px, 100px) minmax(70px, 90px) 1fr 24px;
    gap: 8px;
    align-items: center;
    padding: 8px;
    border-bottom: 2px solid var(--divider-color);
    font-weight: 500;
    font-size: 12px;
    color: var(--secondary-text-color);
    text-transform: uppercase;
  }

  .header-cell {
    text-align: left;
  }

  .time-block-editor {
    display: grid;
    grid-template-columns: minmax(80px, 100px) minmax(80px, 100px) minmax(70px, 90px) 1fr 24px;
    gap: 8px;
    align-items: center;
    padding: 8px;
    border-bottom: 1px solid var(--divider-color);
  }

  .time-block-editor.editing {
    background-color: var(--primary-color-light, rgba(3, 169, 244, 0.1));
    border: 1px solid var(--primary-color);
    border-radius: 4px;
    margin: 4px 0;
  }

  .time-block-editor.base-temp-slot {
    opacity: 0.6;
    background-color: var(--divider-color);
  }

  .time-display {
    font-size: 14px;
    color: var(--primary-text-color);
    font-family: monospace;
  }

  .temp-display-group,
  .temp-input-group {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .temp-display {
    font-size: 14px;
    color: var(--primary-text-color);
    font-weight: 500;
  }

  .slot-actions {
    display: flex;
    gap: 4px;
    justify-content: flex-end;
  }

  .slot-actions ha-button {
    font-size: 12px;
  }

  ha-button[disabled] {
    opacity: 0.5;
  }

  .time-input::part(input),
  .temp-input {
    padding: 6px 8px;
    border: 1px solid var(--divider-color);
    border-radius: 4px;
    background-color: var(--card-background-color);
    color: var(--primary-text-color);
    font-size: 14px;
    width: 100%;
    box-sizing: border-box;
  }

  .time-input {
    min-width: 70px;
    max-width: 120px;
  }

  .temp-input {
    max-width: 60px;
  }

  .temp-unit {
    color: var(--secondary-text-color);
    font-size: 14px;
  }

  .remove-btn {
    --ha-icon-button-size: 32px;
    color: var(--secondary-text-color);
  }

  .remove-btn[disabled] {
    opacity: 0.5;
  }

  .color-indicator {
    width: 20px;
    height: 20px;
    border-radius: 4px;
    border: 1px solid var(--divider-color);
    flex-shrink: 0;
  }

  .add-btn {
    margin: 12px 0;
    width: 100%;
    --ha-button-color: var(--primary-color);
  }

  .editor-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid var(--divider-color);
  }

  /* Mobile Optimization */
  @media (max-width: 768px) {
    ha-dialog {
      --ha-dialog-max-width: 100vw;
      --ha-dialog-max-height: 100vh;
    }

    .dialog-content {
      max-height: calc(100vh - 150px);
    }

    .editor-header h3 {
      font-size: 18px;
    }

    .editor-actions ha-icon-button {
      --ha-icon-button-size: 44px;
    }

    .editor-content {
      max-height: 400px;
    }

    /* One track per row child: start, end, temperature, actions, colour.
       The header shares the grid so its labels stay above their values. */
    .time-block-header,
    .time-block-editor {
      grid-template-columns: minmax(56px, 90px) minmax(56px, 90px) minmax(64px, 80px) 1fr 20px;
      gap: 6px;
    }

    .time-block-header {
      padding: 8px 6px;
    }

    .time-block-editor {
      padding: 10px 6px;
    }

    .time-input::part(input),
    .temp-input {
      padding: 10px 8px;
      font-size: 16px;
      min-height: 44px;
    }

    .temp-unit {
      font-size: 13px;
    }

    .editor-footer {
      flex-direction: column-reverse;
      gap: 8px;
    }

    .editor-footer ha-button {
      width: 100%;
    }

    .warning-item {
      font-size: 12px;
    }
  }

  /* Small mobile devices (portrait phones) */
  @media (max-width: 480px) {
    .time-block-header,
    .time-block-editor {
      grid-template-columns: minmax(48px, 72px) minmax(48px, 72px) minmax(56px, 72px) 1fr 16px;
      gap: 4px;
      padding: 8px 4px;
    }

    .editor-header h3 {
      font-size: 16px;
    }
  }

  /* Landscape mobile optimization */
  @media (max-width: 768px) and (orientation: landscape) {
    .editor-content {
      max-height: calc(100vh - 200px);
    }
  }
`;var yi=function(e,t,i,s){var a,r=arguments.length,n=r<3?t:null===s?s=Object.getOwnPropertyDescriptor(t,i):s;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(e,t,i,s);else for(var o=e.length-1;o>=0;o--)(a=e[o])&&(n=(r<3?a(n):r>3?a(t,i,n):a(t,i))||n);return r>3&&n&&Object.defineProperty(t,i,n),n};const xi="24:00",ki="23:59",$i=/^(\d{1,2})(?:[:.]?(\d{2}))?$/;let wi=class extends oe{constructor(){super(...arguments),this.value="",this.label="",this.mode="auto",this.endOfDay=!1,this._invalid=!1}static{this.styles=n`
    :host {
      display: block;
      min-width: 0;
    }

    input {
      width: 100%;
      box-sizing: border-box;
      font: inherit;
    }

    input[aria-invalid="true"] {
      border-color: var(--error-color, #db4437) !important;
    }
  `}get invalid(){return this._invalid}get resolvedMode(){return"auto"===this.mode?function(e=("undefined"==typeof navigator?"":navigator.userAgent)){if("undefined"!=typeof document){const e=document.createElement("input");if(e.setAttribute("type","time"),"time"!==e.type)return"text"}return/\bFirefox\//.test(e)&&!/\bAndroid\b/.test(e)?"text":"native"}():this.mode}focus(e){this.renderRoot.querySelector("input")?.focus(e)}willUpdate(e){e.has("value")&&(this._draft=void 0,this._invalid=!1)}render(){return"native"===this.resolvedMode?O`
        <input
          part="input"
          type="time"
          aria-label=${this.label}
          .value=${this.endOfDay&&this.value===xi?ki:this.value}
          @change=${this._handleNativeChange}
        />
      `:O`
      <input
        part="input"
        type="text"
        inputmode="numeric"
        enterkeyhint="done"
        autocomplete="off"
        spellcheck="false"
        maxlength="5"
        placeholder="HH:MM"
        pattern=${"[0-9]{1,2}([:.]?[0-9]{2})?"}
        aria-label=${this.label}
        aria-invalid=${this._invalid?"true":"false"}
        .value=${this._draft??this.value}
        @input=${this._handleTextInput}
        @change=${this._handleTextChange}
        @keydown=${this._handleTextKeydown}
      />
    `}_handleNativeChange(e){e.stopPropagation();let t=e.target.value;this.endOfDay&&t===ki&&(t=xi),this._commit(t)}_handleTextInput(e){this._draft=e.target.value,this._invalid=!1}_handleTextKeydown(e){"Enter"===e.key&&this._commitText(e.target)}_handleTextChange(e){e.stopPropagation(),this._commitText(e.target)}_commitText(e){const t=e.value;if(""===t.trim())return this._draft=void 0,this._invalid=!1,void(e.value=this.value);const i=function(e,t=!1){const i=$i.exec(e.trim());if(!i)return null;const s=parseInt(i[1],10),a=void 0===i[2]?0:parseInt(i[2],10);if(t&&24===s&&0===a)return xi;if(s>23||a>59)return null;const r=`${String(s).padStart(2,"0")}:${String(a).padStart(2,"0")}`;return t&&r===ki?xi:r}(t,this.endOfDay);if(null===i)return this._draft=t,void(this._invalid=!0);this._draft=void 0,this._invalid=!1,e.value=i,this._commit(i)}_commit(e){e!==this.value&&(this.value=e,this.dispatchEvent(new Event("change",{bubbles:!0})))}};yi([he()],wi.prototype,"value",void 0),yi([he()],wi.prototype,"label",void 0),yi([he()],wi.prototype,"mode",void 0),yi([he({type:Boolean,attribute:"end-of-day"})],wi.prototype,"endOfDay",void 0),yi([_e()],wi.prototype,"_draft",void 0),yi([_e()],wi.prototype,"_invalid",void 0),wi=yi([pi("hmip-time-input")],wi);var Si=function(e,t,i,s){var a,r=arguments.length,n=r<3?t:null===s?s=Object.getOwnPropertyDescriptor(t,i):s;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(e,t,i,s);else for(var o=e.length-1;o>=0;o--)(a=e[o])&&(n=(r<3?a(n):r>3?a(t,i,n):a(t,i))||n);return r>3&&n&&Object.defineProperty(t,i,n),n};let Ci=class extends oe{constructor(){super(),this.open=!1,this.minTemp=5,this.maxTemp=30.5,this.tempStep=.5,this.temperatureUnit="°C",this.hourFormat="24",this._validationWarnings=[],this._slotTimeErrors=[],this._dirtyWeekdays=[],this._confirmDiscard=!1,this._dialogEpoch=0,this._drafts=new Map,this._baselines=new Map,this._historyStack=[],this._historyIndex=-1,this._keyDownHandler=this._handleKeyDown.bind(this)}connectedCallback(){super.connectedCallback(),window.addEventListener("keydown",this._keyDownHandler)}disconnectedCallback(){super.disconnectedCallback(),window.removeEventListener("keydown",this._keyDownHandler)}willUpdate(e){if(super.willUpdate(e),(e.has("open")||e.has("weekday"))&&this.open&&this.weekday){const t=e.get("open"),i=e.get("weekday");(!t&&this.open||this.open&&i!==this.weekday)&&this._resetSession(this.weekday)}}updated(e){super.updated(e),e.has("open")&&this.open&&!e.get("open")&&this.updateComplete.then(()=>{const e=this.shadowRoot?.querySelector(".weekday-tab, .base-temp-input, ha-button");e?.focus()})}_resetSession(e){this._drafts.clear(),this._baselines.clear(),this._dirtyWeekdays=[],this._confirmDiscard=!1,this._showWeekday(e)}_showWeekday(e){this._editingWeekday=e,this._editingSlotIndex=void 0,this._editingSlotData=void 0;const t=this._drafts.get(e);if(t)return this._editingBlocks=t.blocks,this._editingBaseTemperature=t.baseTemperature,this._historyStack=t.historyStack,this._historyIndex=t.historyIndex,void this._updateValidationWarnings();this._editingBlocks=this._getParsedBlocks(e);const i=this.scheduleData?.[e];if(i){const{baseTemperature:e}=_t(i);this._editingBaseTemperature=e}else this._editingBaseTemperature=20;this._baselines.set(e,this._serializeDay(this._editingBlocks,this._editingBaseTemperature)),this._historyStack=[JSON.parse(JSON.stringify(this._editingBlocks))],this._historyIndex=0,this._updateValidationWarnings()}_stashCurrentWeekday(){this._editingWeekday&&this._editingBlocks&&void 0!==this._editingBaseTemperature&&this._drafts.set(this._editingWeekday,{blocks:this._editingBlocks,baseTemperature:this._editingBaseTemperature,historyStack:this._historyStack,historyIndex:this._historyIndex})}_serializeDay(e,t){return JSON.stringify(pt(e,t))}_refreshDirtyState(){if(!this._editingWeekday||!this._editingBlocks)return;if(void 0===this._editingBaseTemperature)return;const e=this._editingWeekday,t=this._serializeDay(this._editingBlocks,this._editingBaseTemperature)!==this._baselines.get(e),i=this._dirtyWeekdays.includes(e);t!==i&&(this._dirtyWeekdays=tt.filter(i=>i===e?t:this._dirtyWeekdays.includes(i)))}_collectChangedDays(){return this._stashCurrentWeekday(),this._dirtyWeekdays.flatMap(e=>{const t=this._drafts.get(e);return t?[{weekday:e,blocks:t.blocks,baseTemperature:t.baseTemperature}]:[]})}_getParsedBlocks(e){if(this.scheduleData){const t=this.scheduleData[e];if(!t)return[];const{blocks:i}=_t(t);return i}return[]}_getWeekdayLabel(e,t){return"long"===t?this.translations?.weekdayLongLabels[e]??e:this.translations?.weekdayShortLabels[e]??e.slice(0,2)}_formatTimeDisplay(e){return dt(e,this.hourFormat)}_formatValidationParams(e){if(!e)return{};const t={};for(const[i,s]of Object.entries(e))"weekday"===i&&tt.includes(s)?t.weekday=this._getWeekdayLabel(s,"long"):t[i]=s;return t}_translateValidationMessage(e){const t=this.translations?.validationMessages[e.key]||e.key,i=this._formatValidationParams(e.params);e.nested&&(i.details=this._translateValidationMessage(e.nested));let s=t;for(const[e,t]of Object.entries(i))s=s.replace(`{${e}}`,t);return s}_saveHistoryState(){if(!this._editingBlocks)return;const e=JSON.parse(JSON.stringify(this._editingBlocks));this._historyStack=this._historyStack.slice(0,this._historyIndex+1),this._historyStack.push(e),this._historyIndex++,this._historyStack.length>50&&(this._historyStack.shift(),this._historyIndex--)}_undo(){this._historyIndex<=0||(this._historyIndex--,this._editingBlocks=JSON.parse(JSON.stringify(this._historyStack[this._historyIndex])),this._commitEdit())}_redo(){this._historyIndex>=this._historyStack.length-1||(this._historyIndex++,this._editingBlocks=JSON.parse(JSON.stringify(this._historyStack[this._historyIndex])),this._commitEdit())}_canUndo(){return this._historyIndex>0}_canRedo(){return this._historyIndex<this._historyStack.length-1}_handleKeyDown(e){if(!this.open||!this._editingWeekday||!this._editingBlocks)return;const t=e.ctrlKey||e.metaKey;t&&"z"===e.key&&!e.shiftKey?(e.preventDefault(),this._undo()):t&&("y"===e.key||"z"===e.key&&e.shiftKey)&&(e.preventDefault(),this._redo())}_commitEdit(){this._updateValidationWarnings(),this._refreshDirtyState(),this._stashCurrentWeekday()}_updateValidationWarnings(){this._validationWarnings=this._editingBlocks?function(e,t=5,i=30.5){const s=[];if(0===e.length)return s;for(let t=0;t<e.length-1;t++){const i=e[t];i.endMinutes<i.startMinutes&&s.push({key:"blockEndBeforeStart",params:{block:`${t+1}`}}),i.endMinutes===i.startMinutes&&s.push({key:"blockZeroDuration",params:{block:`${t+1}`}})}const a=e[e.length-1];return a.endMinutes<a.startMinutes&&s.push({key:"blockEndBeforeStart",params:{block:`${e.length}`}}),e.forEach((e,a)=>{(e.startMinutes<0||e.startMinutes>1440)&&s.push({key:"invalidStartTime",params:{block:`${a+1}`}}),(e.endMinutes<0||e.endMinutes>1440)&&s.push({key:"invalidEndTime",params:{block:`${a+1}`}}),(e.temperature<t||e.temperature>i)&&s.push({key:"temperatureOutOfRange",params:{block:`${a+1}`,min:`${t}`,max:`${i}`}})}),s}(this._editingBlocks,this.minTemp,this.maxTemp):[]}_startSlotEdit(e){if(!this._editingBlocks||e<0||e>=this._editingBlocks.length)return;const t=this._editingBlocks[e];this._editingSlotIndex=e,this._slotTimeErrors=[],this._editingSlotData={startTime:t.startTime,endTime:t.endTime,temperature:t.temperature}}_startSlotEditFromDisplay(e,t){if(!this._editingBlocks)return;const i=t[e],s=this._editingBlocks.findIndex(e=>e.startMinutes===i.startMinutes&&e.endMinutes===i.endMinutes&&e.temperature===i.temperature);-1!==s&&this._startSlotEdit(s)}_cancelSlotEdit(){this._editingSlotIndex=void 0,this._editingSlotData=void 0}_saveSlotEdit(){if(void 0===this._editingSlotIndex||!this._editingSlotData||!this._editingBlocks||void 0===this._editingBaseTemperature)return;const e=this._editingSlotIndex,t=[...this.shadowRoot?.querySelectorAll("hmip-time-input")??[]].filter(e=>e.invalid);if(t.length>0)return void(this._slotTimeErrors=t.map(t=>({key:t.endOfDay?"invalidEndTime":"invalidStartTime",params:{block:`${e+1}`}})));this._slotTimeErrors=[];const{startTime:i,endTime:s,temperature:a}=this._editingSlotData,r={startTime:i,startMinutes:ot(i),endTime:s,endMinutes:ot(s),temperature:a,slot:e+1},n=this._editingBlocks.filter((t,i)=>i!==e),o=function(e,t){const i=[],s=t.startMinutes,a=t.endMinutes,r=[...e].sort((e,t)=>e.startMinutes-t.startMinutes);for(const e of r){const t=e.startMinutes,r=e.endMinutes;r<=s||t>=a?i.push(e):(t<s&&i.push({...e,endTime:lt(s),endMinutes:s,slot:i.length+1}),r>a&&i.push({...e,startTime:lt(a),startMinutes:a,slot:i.length+1}))}i.push({...t,slot:i.length+1});const n=i.sort((e,t)=>e.startMinutes-t.startMinutes);return ut(n)}(n,r),l=ut(mt(o));this._saveHistoryState(),this._editingBlocks=l,this._editingSlotIndex=void 0,this._editingSlotData=void 0,this._commitEdit()}_addNewSlot(){if(!this._editingBlocks||void 0===this._editingBaseTemperature)return;if(this._editingBlocks.length>=12)return;let e=0,t=60;if(this._editingBlocks.length>0){const i=mt(this._editingBlocks),s=i[i.length-1];if(s.endMinutes<1440)e=s.endMinutes,t=Math.min(e+60,1440);else{let s=!1;for(let a=0;a<i.length;a++){const r=0===a?0:i[a-1].endMinutes;if(i[a].startMinutes>r){e=r,t=i[a].startMinutes,s=!0;break}}if(!s)return}}const i=Math.min(this._editingBaseTemperature+2,this.maxTemp),s={startTime:lt(e),startMinutes:e,endTime:lt(t),endMinutes:t,temperature:i,slot:this._editingBlocks.length+1};this._saveHistoryState();const a=mt([...this._editingBlocks,s]);this._editingBlocks=a;const r=a.findIndex(i=>i.startMinutes===e&&i.endMinutes===t);r>=0&&this._startSlotEdit(r),this._commitEdit()}_removeTimeBlockByIndex(e,t){if(!this._editingBlocks||void 0===this._editingBaseTemperature)return;const i=t[e],s=this._editingBlocks.findIndex(e=>e.startMinutes===i.startMinutes&&e.endMinutes===i.endMinutes&&e.temperature===i.temperature);if(-1===s)return;this._saveHistoryState();const a=this._editingBlocks.filter((e,t)=>t!==s);this._editingBlocks=ut(mt(a)),this._commitEdit()}_switchToWeekday(e){e!==this._editingWeekday&&void 0===this._editingSlotIndex&&(this._stashCurrentWeekday(),this._showWeekday(e))}_onDialogClosed(){if(this._stashCurrentWeekday(),this._dirtyWeekdays.length>0)return this._confirmDiscard=!0,void this._dialogEpoch++;this._closeEditor()}_cancelDiscard(){this._confirmDiscard=!1}_requestClose(){this._stashCurrentWeekday(),this._dirtyWeekdays.length>0?this._confirmDiscard=!0:this._closeEditor()}_closeEditor(){this._editingWeekday=void 0,this._editingBlocks=void 0,this._editingBaseTemperature=void 0,this._editingSlotIndex=void 0,this._editingSlotData=void 0,this._historyStack=[],this._historyIndex=-1,this._drafts.clear(),this._baselines.clear(),this._dirtyWeekdays=[],this._confirmDiscard=!1,this.dispatchEvent(new CustomEvent("editor-closed",{bubbles:!0,composed:!0}))}_saveSchedule(){if(!this._editingWeekday)return;const e=this._collectChangedDays();if(0!==e.length){for(const t of e){const e=Dt(pt(t.blocks,t.baseTemperature),this.minTemp,this.maxTemp);if(e)return t.weekday!==this._editingWeekday&&this._showWeekday(t.weekday),void this.dispatchEvent(new CustomEvent("validation-failed",{detail:{error:this._translateValidationMessage(e)},bubbles:!0,composed:!0}))}this.dispatchEvent(new CustomEvent("save-schedule",{detail:{days:e},bubbles:!0,composed:!0}))}else this._closeEditor()}render(){return this.open&&this._editingWeekday?$e(this._dialogEpoch,O`
        <ha-dialog
          open
          @closed=${this._onDialogClosed}
          .heading=${this._formatEdit(this._editingWeekday)}
        >
          <div class="dialog-content">
            <!-- Weekday selector tabs -->
            <div class="weekday-tabs">
              ${tt.map(e=>O`
                  <button
                    class="weekday-tab ${e===this._editingWeekday?"active":""} ${this._dirtyWeekdays.includes(e)?"dirty":""}"
                    .disabled=${void 0!==this._editingSlotIndex||this._confirmDiscard}
                    .title=${this._dirtyWeekdays.includes(e)?this.translations?.unsavedChanges??"Unsaved changes":""}
                    @click=${()=>this._switchToWeekday(e)}
                  >
                    ${this._getWeekdayLabel(e,"short")}
                  </button>
                `)}
            </div>

            <!-- Editor content in dialog -->
            <div class="dialog-editor">
              ${this._confirmDiscard?this._renderDiscardConfirm():this._renderEditor()}
            </div>
          </div>
        </ha-dialog>
      `):O``}_renderDiscardConfirm(){const e=this._dirtyWeekdays.map(e=>this._getWeekdayLabel(e,"long")).join(", ");return O`
      <div class="discard-confirm">
        <ha-alert alert-type="warning" .title=${this.translations?.unsavedChanges??""}>
          ${this.translations?.confirmDiscardChanges??"Discard your unsaved changes?"}
          <div class="discard-days">${e}</div>
        </ha-alert>
        <div class="editor-footer">
          <ha-button @click=${this._cancelDiscard}>
            ${this.translations?.keepEditing??"Keep editing"}
          </ha-button>
          <ha-button class="discard-btn" @click=${this._closeEditor}>
            ${this.translations?.discard??"Discard"}
          </ha-button>
        </div>
      </div>
    `}_formatEdit(e){return(this.translations?.edit??"Edit {weekday}").replace("{weekday}",this._getWeekdayLabel(e,"long"))}_renderEditor(){if(!this._editingWeekday||!this._editingBlocks)return O``;const e=void 0!==this._editingBaseTemperature?vt(this._editingBlocks,this._editingBaseTemperature):this._editingBlocks;return O`
      <div class="editor">
        <div class="editor-header">
          <h3>${this._formatEdit(this._editingWeekday)}</h3>
          <div class="editor-actions">
            <ha-icon-button
              .path=${"M12.5,8C9.85,8 7.45,9 5.6,10.6L2,7V16H11L7.38,12.38C8.77,11.22 10.54,10.5 12.5,10.5C16.04,10.5 19.05,12.81 20.1,16L22.47,15.22C21.08,11.03 17.15,8 12.5,8Z"}
              @click=${this._undo}
              .disabled=${!this._canUndo()}
              .label=${this.translations?.undoShortcut??"Undo"}
            ></ha-icon-button>
            <ha-icon-button
              .path=${"M18.4,10.6C16.55,9 14.15,8 11.5,8C6.85,8 2.92,11.03 1.54,15.22L3.9,16C4.95,12.81 7.95,10.5 11.5,10.5C13.45,10.5 15.23,11.22 16.62,12.38L13,16H22V7L18.4,10.6Z"}
              @click=${this._redo}
              .disabled=${!this._canRedo()}
              .label=${this.translations?.redoShortcut??"Redo"}
            ></ha-icon-button>
            <ha-icon-button
              .path=${"M19,6.41L17.59,5L12,10.59L6.41,5L5,6.41L10.59,12L5,17.59L6.41,19L12,13.41L17.59,19L19,17.59L13.41,12L19,6.41Z"}
              @click=${this._requestClose}
              .label=${this.translations?.close??"Close"}
            ></ha-icon-button>
          </div>
        </div>

        <div aria-live="polite">
          ${void 0!==this._editingSlotIndex&&this._slotTimeErrors.length>0?O`
                  <ha-alert alert-type="error">
                    <ul class="warnings-list">
                      ${this._slotTimeErrors.map(e=>O`<li class="warning-item">
                            ${this._translateValidationMessage(e)}
                          </li>`)}
                    </ul>
                  </ha-alert>
                `:""}
          ${this._validationWarnings.length>0?O`
                  <ha-alert alert-type="warning" .title=${this.translations?.warningsTitle??""}>
                    <ul class="warnings-list">
                      ${this._validationWarnings.map(e=>O`<li class="warning-item">
                            ${this._translateValidationMessage(e)}
                          </li>`)}
                    </ul>
                  </ha-alert>
                `:""}
        </div>

        <!-- Base Temperature Section -->
        <div class="base-temperature-section">
          <div class="base-temperature-header">
            <span class="base-temp-label">${this.translations?.baseTemperature??""}</span>
            <span class="base-temp-description"
              >${this.translations?.baseTemperatureDescription??""}</span
            >
          </div>
          <div class="base-temperature-input">
            <input
              type="number"
              class="temp-input base-temp-input"
              .value=${this._editingBaseTemperature?.toString()||"20.0"}
              step=${this.tempStep}
              min=${this.minTemp}
              max=${this.maxTemp}
              @change=${e=>{this._saveHistoryState(),this._editingBaseTemperature=parseFloat(e.target.value),this._commitEdit(),this.requestUpdate()}}
            />
            <span class="temp-unit">${this.temperatureUnit}</span>
            <div
              class="color-indicator"
              style="background-color: ${ct(this._editingBaseTemperature||20)}"
            ></div>
          </div>
        </div>

        <div class="editor-content-label">${this.translations?.temperaturePeriods??""}</div>
        <div class="editor-content">
          <div class="time-block-header">
            <span class="header-cell header-from">${this.translations?.from??""}</span>
            <span class="header-cell header-to">${this.translations?.to??""}</span>
            <span class="header-cell header-temp">Temp</span>
            <span class="header-cell header-actions"></span>
          </div>
          ${e.map((t,i)=>{const s=this._editingBlocks.findIndex(e=>e.startMinutes===t.startMinutes&&e.endMinutes===t.endMinutes),a=!(-1!==s);return void 0!==this._editingSlotIndex&&this._editingSlotIndex===s&&void 0!==this._editingSlotData&&this._editingSlotData?O`
                <div class="time-block-editor editing">
                  <hmip-time-input
                    class="time-input"
                    .label=${this.translations?.from??""}
                    .value=${this._editingSlotData.startTime}
                    @change=${e=>{this._editingSlotData&&(this._editingSlotData={...this._editingSlotData,startTime:e.target.value},this.requestUpdate())}}
                  ></hmip-time-input>
                  <hmip-time-input
                    class="time-input"
                    end-of-day
                    .label=${this.translations?.to??""}
                    .value=${this._editingSlotData.endTime}
                    @change=${e=>{this._editingSlotData&&(this._editingSlotData={...this._editingSlotData,endTime:e.target.value},this.requestUpdate())}}
                  ></hmip-time-input>
                  <div class="temp-input-group">
                    <input
                      type="number"
                      class="temp-input"
                      .value=${this._editingSlotData.temperature.toString()}
                      step=${this.tempStep}
                      min=${this.minTemp}
                      max=${this.maxTemp}
                      @change=${e=>{this._editingSlotData&&(this._editingSlotData={...this._editingSlotData,temperature:parseFloat(e.target.value)},this.requestUpdate())}}
                    />
                    <span class="temp-unit">${this.temperatureUnit}</span>
                  </div>
                  <div class="slot-actions">
                    <ha-button @click=${this._saveSlotEdit}>
                      ${this.translations?.saveSlot??"Save"}
                    </ha-button>
                    <ha-button @click=${this._cancelSlotEdit}>
                      ${this.translations?.cancelSlotEdit??"Cancel"}
                    </ha-button>
                  </div>
                  <div
                    class="color-indicator"
                    style="background-color: ${ct(this._editingSlotData.temperature)}"
                  ></div>
                </div>
              `:O`
              <div class="time-block-editor ${a?"base-temp-slot":""}">
                <span class="time-display">${this._formatTimeDisplay(t.startTime)}</span>
                <span class="time-display">${this._formatTimeDisplay(t.endTime)}</span>
                <div class="temp-display-group">
                  <span class="temp-display">${t.temperature.toFixed(1)}</span>
                  <span class="temp-unit">${this.temperatureUnit}</span>
                </div>
                <div class="slot-actions">
                  ${a?O``:O`
                          <ha-button
                            @click=${()=>this._startSlotEditFromDisplay(i,e)}
                            .disabled=${void 0!==this._editingSlotIndex}
                          >
                            ${this.translations?.editSlot??"Edit"}
                          </ha-button>
                          <ha-icon-button
                            class="remove-btn"
                            .path=${"M19,4H15.5L14.5,3H9.5L8.5,4H5V6H19M6,19A2,2 0 0,0 8,21H16A2,2 0 0,0 18,19V7H6V19Z"}
                            @click=${()=>this._removeTimeBlockByIndex(i,e)}
                            .disabled=${void 0!==this._editingSlotIndex}
                            .label=${this.translations?.removeSlot??"Remove"}
                          ></ha-icon-button>
                        `}
                </div>
                <div
                  class="color-indicator"
                  style="background-color: ${ct(t.temperature)}"
                ></div>
              </div>
            `})}
          ${this._editingBlocks.length<12&&void 0===this._editingSlotIndex?O`
                  <ha-button class="add-btn" @click=${this._addNewSlot}>
                    ${this.translations?.addTimeBlock??"+ Add Time Block"}
                  </ha-button>
                `:""}
        </div>

        <div class="editor-footer">
          <ha-button @click=${this._requestClose}>
            ${this.translations?.cancel??"Cancel"}
          </ha-button>
          <ha-button class="save-btn" @click=${this._saveSchedule}>
            ${this._dirtyWeekdays.length>1?this.translations?.saveAll??"Save all":this.translations?.save??"Save"}
          </ha-button>
        </div>
      </div>
    `}static{this.styles=bi}};Si([he({type:Boolean})],Ci.prototype,"open",void 0),Si([he({type:String})],Ci.prototype,"weekday",void 0),Si([he({attribute:!1})],Ci.prototype,"scheduleData",void 0),Si([he({type:Number})],Ci.prototype,"minTemp",void 0),Si([he({type:Number})],Ci.prototype,"maxTemp",void 0),Si([he({type:Number})],Ci.prototype,"tempStep",void 0),Si([he({type:String})],Ci.prototype,"temperatureUnit",void 0),Si([he({type:String})],Ci.prototype,"hourFormat",void 0),Si([he({attribute:!1})],Ci.prototype,"translations",void 0),Si([_e()],Ci.prototype,"_editingWeekday",void 0),Si([_e()],Ci.prototype,"_editingBlocks",void 0),Si([_e()],Ci.prototype,"_editingBaseTemperature",void 0),Si([_e()],Ci.prototype,"_validationWarnings",void 0),Si([_e()],Ci.prototype,"_slotTimeErrors",void 0),Si([_e()],Ci.prototype,"_editingSlotIndex",void 0),Si([_e()],Ci.prototype,"_editingSlotData",void 0),Si([_e()],Ci.prototype,"_dirtyWeekdays",void 0),Si([_e()],Ci.prototype,"_confirmDiscard",void 0),Si([_e()],Ci.prototype,"_dialogEpoch",void 0),Ci=Si([pi("hmip-schedule-editor")],Ci);const Ei=n`
  :host {
    display: block;
  }

  .schedule-list {
    display: flex;
    flex-direction: column;
  }

  .toolbar {
    margin-top: 12px;
    display: flex;
    justify-content: flex-end;
  }

  .collapse-toggle {
    display: flex;
    justify-content: center;
    margin-top: 8px;
  }

  .collapse-toggle ha-button {
    --ha-button-color: var(--secondary-text-color);
    font-size: 13px;
  }

  ha-button {
    --ha-button-color: var(--primary-color);
  }

  .no-data {
    text-align: center;
    padding: 32px;
    color: var(--secondary-text-color);
  }

  .events-table {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .event-card {
    border: 1px solid var(--divider-color);
    border-radius: 8px;
    overflow: hidden;
    transition: background-color 0.2s;
  }

  .event-card.inactive {
    opacity: 0.5;
  }

  .event-card:hover {
    background-color: rgba(var(--rgb-primary-color, 3, 169, 244), 0.05);
  }

  .event-row-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 16px 4px;
    gap: 8px;
  }

  .col-condition {
    font-weight: 500;
    font-size: 14px;
    color: var(--primary-text-color);
    flex: 1;
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .col-actions {
    display: flex;
    gap: 0;
    flex-shrink: 0;
  }

  ha-icon-button {
    --ha-icon-button-size: 36px;
    color: var(--secondary-text-color);
  }

  .event-row-details {
    padding: 0 16px 4px;
  }

  .col-details-text {
    font-size: 13px;
    color: var(--secondary-text-color);
  }

  .event-row-bottom {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 16px 10px;
    gap: 12px;
  }

  .col-weekdays {
    flex: 1;
    min-width: 0;
    overflow: hidden;
  }

  .weekday-badges {
    display: flex;
    gap: 3px;
    flex-wrap: wrap;
  }

  .weekday-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 26px;
    padding: 2px 4px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 500;
    line-height: 1;
  }

  .weekday-badge.active {
    background-color: var(--primary-color);
    color: var(--text-primary-color);
  }

  .weekday-badge.inactive {
    background-color: var(--divider-color);
    color: var(--disabled-text-color, var(--secondary-text-color));
    opacity: 0.5;
  }

  .col-details {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
    font-size: 13px;
  }

  .col-state {
    color: var(--primary-text-color);
  }

  .col-state .level-2 {
    color: var(--secondary-text-color);
    font-size: 0.9em;
  }

  .col-duration {
    color: var(--secondary-text-color);
  }

  /* Mobile Optimization */
  @media (max-width: 768px) {
    .event-row-top {
      padding: 8px 12px 4px;
    }

    .event-row-details {
      padding: 0 12px 4px;
    }

    .event-row-bottom {
      padding: 0 12px 8px;
      flex-wrap: wrap;
    }

    ha-icon-button {
      --ha-icon-button-size: 44px;
    }

    .weekday-badge {
      min-width: 22px;
      padding: 2px 3px;
      font-size: 10px;
    }
  }

  @media (max-width: 480px) {
    .col-condition {
      font-size: 13px;
    }

    .weekday-badge {
      min-width: 20px;
      padding: 1px 2px;
      font-size: 9px;
    }
  }

  /* Swipe-to-delete wrapper */
  .event-card-wrapper {
    position: relative;
    overflow: hidden;
    border-radius: 8px;
  }

  .swipe-delete-bg {
    position: absolute;
    right: 0;
    top: 0;
    bottom: 0;
    width: 80px;
    background: var(--error-color, #db4437);
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    border-radius: 0 8px 8px 0;
  }

  .swipe-delete-bg ha-icon {
    --ha-icon-display-size: 24px;
    color: white;
  }

  .event-card.swiping {
    transition: none !important;
  }

  /* Touch device optimizations */
  @media (hover: none) and (pointer: coarse) {
    .event-card:hover {
      background-color: transparent;
    }

    .event-card:active {
      background-color: rgba(var(--rgb-primary-color, 3, 169, 244), 0.1);
    }

    .event-card:not(.swiping) {
      transition:
        transform 0.2s ease-out,
        background-color 0.2s;
    }
  }
`;var Ai=function(e,t,i,s){var a,r=arguments.length,n=r<3?t:null===s?s=Object.getOwnPropertyDescriptor(t,i):s;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(e,t,i,s);else for(var o=e.length-1;o>=0;o--)(a=e[o])&&(n=(r<3?a(n):r>3?a(t,i,n):a(t,i))||n);return r>3&&n&&Object.defineProperty(t,i,n),n};let Di=class extends oe{constructor(){super(...arguments),this.editable=!0,this.collapseAfter=0,this._expanded=!1,this._swipeX=0,this._touchStartX=0,this._touchStartY=0,this._isSwiping=!1,this._isScrolling=!1}static{this.styles=Ei}_onTouchStart(e,t){if(!this.editable)return;const i=e.touches[0];this._touchStartX=i.clientX,this._touchStartY=i.clientY,this._isSwiping=!1,this._isScrolling=!1,this._swipingGroupNo=t,this._swipeX=0}_onTouchMove(e){if(!this._swipingGroupNo)return;const t=e.touches[0],i=t.clientX-this._touchStartX;if(!this._isSwiping&&!this._isScrolling){if(Math.abs(t.clientY-this._touchStartY)>10)return this._isScrolling=!0,this._swipingGroupNo=void 0,void(this._swipeX=0);Math.abs(i)>10&&(this._isSwiping=!0)}this._isScrolling||this._isSwiping&&(e.preventDefault(),this._swipeX=Math.min(0,i))}_onTouchEnd(e){this._swipingGroupNo&&this._isSwiping?Math.abs(this._swipeX)>=120?(this.dispatchEvent(new CustomEvent("delete-event",{bubbles:!0,composed:!0,detail:{entry:e}})),this._resetSwipe()):(this._swipeX=0,setTimeout(()=>this._resetSwipe(),200)):this._resetSwipe()}_resetSwipe(){this._swipingGroupNo=void 0,this._swipeX=0,this._isSwiping=!1,this._isScrolling=!1}_handleAdd(){this.dispatchEvent(new CustomEvent("add-event",{bubbles:!0,composed:!0}))}_handleEdit(e){this.dispatchEvent(new CustomEvent("edit-event",{bubbles:!0,composed:!0,detail:{entry:e}}))}_handleDelete(e){this.dispatchEvent(new CustomEvent("delete-event",{bubbles:!0,composed:!0,detail:{entry:e}}))}_getConditionDisplay(e){return function(e,t,i){const s=function(e,t,i){const s="sunset"===e?i.sunset:i.sunrise;return 0===t?s:`${s} ${t>0?"+":""}${t}min`}(e.astro_type,e.astro_offset_minutes,i),a=e.time;switch(e.condition){case"fixed_time":default:return{label:t,details:a};case"astro":return{label:t,details:s};case"earliest":case"latest":case"astro_if_before_fixed":case"astro_if_after_fixed":return{label:t,details:`${s} / ${a}`};case"fixed_if_before_astro":case"fixed_if_after_astro":return{label:t,details:`${a} / ${s}`}}}(e,this.translations.conditionLabels[e.condition]||e.condition,this.translations.conditionSummaryLabels)}_toggleExpanded(){this._expanded=!this._expanded}render(){if(!this.scheduleData)return O`<div class="no-data">${this.translations.loading}</div>`;const e=function(e){const t=[];for(const[i,s]of Object.entries(e))t.push({...s,groupNo:i,isActive:gt(s)});return t.sort((e,t)=>e.time.localeCompare(t.time)),t}(this.scheduleData);if(0===e.length)return O`
        <div class="no-data">
          <p>${this.translations.noScheduleEvents}</p>
          ${this.editable?O`<ha-button @click=${this._handleAdd}>
                  ${this.translations.addEvent}
                </ha-button>`:""}
        </div>
      `;const t=this.collapseAfter>0&&e.length>this.collapseAfter,i=t&&!this._expanded?e.slice(0,this.collapseAfter):e,s=e.length-this.collapseAfter;return O`
      <div class="schedule-list">
        <div class="events-table">
          ${vi(i,e=>e.groupNo,e=>this._renderEvent(e))}
        </div>
        ${t?O`<div class="collapse-toggle">
                <ha-button @click=${this._toggleExpanded}>
                  ${this._expanded?this.translations.showLess:`${this.translations.showMore} (${s})`}
                </ha-button>
              </div>`:""}
        ${this.editable?O`<div class="toolbar">
                <ha-button @click=${this._handleAdd}> ${this.translations.addEvent} </ha-button>
              </div>`:""}
      </div>
    `}_formatLockEntry(e){return"door_lock"===e.lock_mode&&e.lock_action?{lock_autorelock_end:this.translations.lockActionLockAutorelockEnd??"Lock + AR end",lock_autorelock_start:this.translations.lockActionLockAutorelockStart??"Lock + AR start",unlock_autorelock_end:this.translations.lockActionUnlockAutorelockEnd??"Unlock + AR end",autorelock_end:this.translations.lockActionAutorelockEnd??"AR end"}[e.lock_action]??e.lock_action:"user_permission"===e.lock_mode&&e.permission?"granted"===e.permission?this.translations.permissionGranted??"Granted":this.translations.permissionNotGranted??"Not granted":"-"}_renderEvent(e){const t="lock"===this.domain?this._formatLockEntry(e):function(e,t,i){const s=t?rt[t]:void 0;if("binary"===s?.levelType){const t=i?.on??"On";return 0===e?i?.off??"Off":t}return`${Math.round(100*e)}%`}(e.level,this.domain,{on:this.translations.levelOn,off:this.translations.levelOff}),i=xt(e.duration)?this.translations.permanentOn:function(e){if(!e)return"-";const t=wt(e);return t?`${t.value}${{ms:"ms",s:"s",min:"min",h:"h"}[t.unit]}`:e}(e.duration),{label:s,details:a}=this._getConditionDisplay(e),r=this._swipingGroupNo===e.groupNo,n=r?this._swipeX:0;return O`
      <div class="event-card-wrapper">
        ${r&&n<-40?O`<div class="swipe-delete-bg">
                <ha-icon .icon=${"mdi:delete"}></ha-icon>
              </div>`:""}
        <div
          class="event-card ${e.isActive?"active":"inactive"} ${r&&this._isSwiping?"swiping":""}"
          style=${r&&this._isSwiping?`transform: translateX(${n}px)`:""}
          @touchstart=${t=>this._onTouchStart(t,e.groupNo)}
          @touchmove=${e=>this._onTouchMove(e)}
          @touchend=${()=>this._onTouchEnd(e)}
        >
          <div class="event-row-top">
            <div class="col-condition">${s}</div>
            ${this.editable?O`<div class="col-actions">
                    <ha-icon-button
                      .path=${"M20.71,7.04C21.1,6.65 21.1,6 20.71,5.63L18.37,3.29C18,2.9 17.35,2.9 16.96,3.29L15.12,5.12L18.87,8.87M3,17.25V21H6.75L17.81,9.93L14.06,6.18L3,17.25Z"}
                      @click=${()=>this._handleEdit(e)}
                      .label=${this.translations?.editEvent??"Edit"}
                    ></ha-icon-button>
                    <ha-icon-button
                      .path=${"M19,4H15.5L14.5,3H9.5L8.5,4H5V6H19M6,19A2,2 0 0,0 8,21H16A2,2 0 0,0 18,19V7H6V19Z"}
                      @click=${()=>this._handleDelete(e)}
                      .label=${this.translations?.deleteEvent??"Delete"}
                    ></ha-icon-button>
                  </div>`:""}
          </div>
          <div class="event-row-details">
            <span class="col-details-text">${a}</span>
          </div>
          <div class="event-row-bottom">
            <div class="col-weekdays">
              <div class="weekday-badges">
                ${tt.map(t=>{const i=e.weekdays.includes(t);return O`<span class="weekday-badge ${i?"active":"inactive"}"
                    >${this.translations.weekdayShortLabels[t]}</span
                  >`})}
              </div>
            </div>
            <div class="col-details">
              <span class="col-state">
                ${t}
                ${null!==e.level_2?O`<span class="level-2"
                        >, ${this.translations.slat}: ${Math.round(100*e.level_2)}%</span
                      >`:""}
              </span>
              ${i&&"-"!==i?O`<span class="col-duration">${i}</span>`:""}
            </div>
          </div>
        </div>
      </div>
    `}};Ai([he({attribute:!1})],Di.prototype,"scheduleData",void 0),Ai([he({attribute:!1})],Di.prototype,"domain",void 0),Ai([he({type:Boolean})],Di.prototype,"editable",void 0),Ai([he({type:Number})],Di.prototype,"collapseAfter",void 0),Ai([he({attribute:!1})],Di.prototype,"translations",void 0),Ai([_e()],Di.prototype,"_expanded",void 0),Ai([_e()],Di.prototype,"_swipingGroupNo",void 0),Ai([_e()],Di.prototype,"_swipeX",void 0),Di=Ai([pi("hmip-device-schedule-list")],Di);const Ii=n`
  :host {
    display: block;
  }

  /* Dialog styles */
  ha-dialog {
    --ha-dialog-max-width: min(500px, 95vw);
    --ha-dialog-max-height: 90vh;
  }

  .editor-content {
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 16px;
    overflow-y: auto;
    max-height: calc(90vh - 200px);
  }

  .form-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .form-group label {
    font-weight: 500;
    font-size: 14px;
    color: var(--primary-text-color);
  }

  .form-group hmip-time-input::part(input),
  .form-group input[type="text"],
  .form-group input[type="number"] {
    padding: 8px;
    border: 1px solid var(--divider-color);
    border-radius: 4px;
    background-color: var(--card-background-color);
    color: var(--primary-text-color);
    font-size: 14px;
  }

  ha-select {
    width: 100%;
  }

  ha-slider {
    width: 100%;
  }

  .slider-group {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .slider-group ha-slider {
    flex: 1;
  }

  .slider-value {
    min-width: 40px;
    text-align: right;
    font-size: 14px;
    color: var(--primary-text-color);
  }

  .duration-row {
    display: flex;
    gap: 8px;
    align-items: center;
  }

  .duration-row input[type="number"] {
    flex: 1;
    padding: 8px;
    border: 1px solid var(--divider-color);
    border-radius: 4px;
    background-color: var(--card-background-color);
    color: var(--primary-text-color);
    font-size: 14px;
  }

  .duration-row input[type="number"]:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .permanent-label {
    margin-bottom: 6px;
  }

  .ramp-permanent-hint {
    margin-bottom: 6px;
    font-size: 14px;
    color: var(--secondary-text-color);
  }

  .duration-row ha-select {
    min-width: 80px;
    flex: 0 0 auto;
  }

  .weekday-checkboxes,
  .channel-checkboxes {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .checkbox-label {
    display: flex;
    align-items: center;
    gap: 4px;
    cursor: pointer;
    font-size: 14px;
  }

  .validation-list {
    margin: 0;
    padding-left: 20px;
    list-style-type: disc;
  }

  .validation-list li {
    font-size: 13px;
    line-height: 1.6;
    margin: 4px 0;
  }

  .editor-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    margin-top: 8px;
    padding-top: 16px;
    border-top: 1px solid var(--divider-color);
  }

  /* Mobile Optimization */
  @media (max-width: 768px) {
    ha-dialog {
      --ha-dialog-max-width: 100vw;
      --ha-dialog-max-height: 100vh;
    }

    .editor-content {
      max-height: calc(100vh - 150px);
    }

    .editor-footer {
      flex-direction: column-reverse;
      gap: 8px;
      position: sticky;
      bottom: 0;
      background-color: var(--card-background-color, #fff);
      margin: 0 -16px -16px;
      padding: 16px;
      z-index: 1;
    }

    .editor-footer ha-button {
      width: 100%;
    }

    .form-group hmip-time-input::part(input),
    .form-group input[type="text"],
    .form-group input[type="number"] {
      font-size: 16px;
      min-height: 44px;
    }
  }
`;var Ti=function(e,t,i,s){var a,r=arguments.length,n=r<3?t:null===s?s=Object.getOwnPropertyDescriptor(t,i):s;if("object"==typeof Reflect&&"function"==typeof Reflect.decorate)n=Reflect.decorate(e,t,i,s);else for(var o=e.length-1;o>=0;o--)(a=e[o])&&(n=(r<3?a(n):r>3?a(t,i,n):a(t,i))||n);return r>3&&n&&Object.defineProperty(t,i,n),n};let Mi=class extends oe{constructor(){super(...arguments),this.open=!1,this.isNewEvent=!1,this._validationErrors=[]}static{this.styles=Ii}willUpdate(e){(e.has("open")||e.has("entry"))&&(this.open&&this.entry?(this._editingEntry={...this.entry},this._validationErrors=[]):this.open||(this._editingEntry=void 0,this._validationErrors=[]))}updated(e){super.updated(e),e.has("open")&&this.open&&!e.get("open")&&this.updateComplete.then(()=>{const e=this.shadowRoot?.querySelector("hmip-time-input, ha-select, input");e?.focus()})}_updateEditingEntry(e){this._editingEntry&&(this._editingEntry={...this._editingEntry,...e},this._validationErrors=[],this.requestUpdate())}_handleClose(){this.dispatchEvent(new CustomEvent("editor-closed",{bubbles:!0,composed:!0}))}_handleSave(){if(!this._editingEntry||void 0===this.groupNo)return;if([...this.shadowRoot?.querySelectorAll("hmip-time-input")??[]].some(e=>e.invalid))return void(this._validationErrors=[this.translations.invalidTime]);const e=function(e,t){const i=[];if(function(e){try{return function(e){const t=e.split(":");if(2!==t.length)throw new Error(`Invalid time format: ${e}`);const i=parseInt(t[0],10),s=parseInt(t[1],10);if(isNaN(i)||isNaN(s)||i<0||i>23||s<0||s>59)throw new Error(`Invalid time values: ${e}`)}(e),!0}catch{return!1}}(e.time)||i.push({field:"time",message:"Time must be in HH:MM format (00:00-23:59)"}),e.weekdays&&0!==e.weekdays.length||i.push({field:"weekdays",message:"At least one weekday must be selected"}),"lock"===t)e.lock_mode?"door_lock"===e.lock_mode?e.lock_action||i.push({field:"lock_action",message:"Lock action must be selected"}):"user_permission"===e.lock_mode&&(e.permission||i.push({field:"permission",message:"Permission must be selected"})):i.push({field:"lock_mode",message:"Lock mode must be selected"});else{const s=t?rt[t]:void 0;"binary"===s?.levelType?0!==e.level&&1!==e.level&&i.push({field:"level",message:"Level must be 0 or 1"}):(e.level<0||e.level>1)&&i.push({field:"level",message:"Level must be between 0.0 and 1.0"})}return"cover"===t&&null!==e.level_2&&(e.level_2<0||e.level_2>1)&&i.push({field:"level_2",message:"Slat position must be between 0.0 and 1.0"}),ft(e.condition)&&(e.astro_offset_minutes<-128||e.astro_offset_minutes>127)&&i.push({field:"astro_offset_minutes",message:"Astro offset must be between -128 and +127 minutes"}),null===e.duration||xt(e.duration)||(null===wt(e.duration)?i.push({field:"duration",message:"Invalid duration format"}):Ct(e.duration)||i.push({field:"duration",message:"Duration factor must be between 0 and 31 per unit, 0 and 30 for h (use the next-larger unit)"})),null===e.ramp_time||xt(e.ramp_time)||(null===wt(e.ramp_time)?i.push({field:"ramp_time",message:"Invalid ramp time format"}):Ct(e.ramp_time)||i.push({field:"ramp_time",message:"Ramp time factor must be between 0 and 31 per unit, 0 and 30 for h (use the next-larger unit)"})),i}(this._editingEntry,this.domain);e.length>0?this._validationErrors=e.map(e=>`${e.field}: ${e.message}`):this.dispatchEvent(new CustomEvent("save-event",{bubbles:!0,composed:!0,detail:{entry:{...this._editingEntry},groupNo:this.groupNo}}))}render(){return this.open&&this._editingEntry?O`
      <ha-dialog
        open
        @closed=${this._handleClose}
        .heading=${this.isNewEvent?this.translations.addEvent:this.translations.editEvent}
      >
        <div class="editor-content">
          ${this._renderTimeFields()} ${this._renderConditionFields()}
          ${this._renderWeekdayFields()}
          ${"lock"===this.domain?this._renderLockFields():this._renderLevelFields()}
          ${this._renderDurationFields()} ${this._renderRampTimeFields()}
          ${this._renderChannelFields()} ${this._renderValidationErrors()}
          <div class="editor-footer">
            <ha-button @click=${this._handleClose}> ${this.translations.cancel} </ha-button>
            <ha-button @click=${this._handleSave}> ${this.translations.save} </ha-button>
          </div>
        </div>
      </ha-dialog>
    `:O``}_renderValidationErrors(){return O`
      <div aria-live="polite">
        ${this._validationErrors.length>0?O`
                <ha-alert alert-type="error">
                  <ul class="validation-list">
                    ${this._validationErrors.map(e=>O`<li>${e}</li>`)}
                  </ul>
                </ha-alert>
              `:""}
      </div>
    `}_renderTimeFields(){return this._editingEntry?O`
      <div class="form-group">
        <label>${this.translations.time}</label>
        <hmip-time-input
          .label=${this.translations.time}
          .value=${this._editingEntry.time}
          @change=${e=>{this._updateEditingEntry({time:e.target.value})}}
        ></hmip-time-input>
      </div>
    `:O``}_renderConditionFields(){if(!this._editingEntry)return O``;if(!at("CONDITION",this.supportedScheduleFields))return O``;const e=ft(this._editingEntry.condition)&&at("ASTRO_TYPE",this.supportedScheduleFields)&&at("ASTRO_OFFSET",this.supportedScheduleFields);return O`
      <div class="form-group">
        <label>${this.translations.condition}</label>
        <ha-select
          .value=${this._editingEntry.condition}
          .options=${it.map(e=>({value:e,label:this.translations.conditionLabels[e]||e}))}
          @selected=${e=>{e.stopPropagation();const t=e.detail.value,i={condition:t};"fixed_time"===t?(i.astro_type=null,i.astro_offset_minutes=0):null===this._editingEntry.astro_type&&(i.astro_type="sunrise"),this._updateEditingEntry(i)}}
          @closed=${e=>e.stopPropagation()}
        ></ha-select>
      </div>
      ${e?O`
              <div class="form-group">
                <label>${this.translations.astroSunrise}/${this.translations.astroSunset}</label>
                <ha-select
                  .value=${this._editingEntry.astro_type||"sunrise"}
                  .options=${[{value:"sunrise",label:this.translations.astroSunrise},{value:"sunset",label:this.translations.astroSunset}]}
                  @selected=${e=>{e.stopPropagation(),this._updateEditingEntry({astro_type:e.detail.value})}}
                  @closed=${e=>e.stopPropagation()}
                ></ha-select>
              </div>
              <div class="form-group">
                <label>${this.translations.astroOffset}</label>
                <input
                  type="number"
                  min="-128"
                  max="127"
                  .value=${String(this._editingEntry.astro_offset_minutes)}
                  @input=${e=>{const t=parseInt(e.target.value,10);isNaN(t)||this._updateEditingEntry({astro_offset_minutes:t})}}
                />
              </div>
            `:""}
    `}_renderWeekdayFields(){return this._editingEntry?O`
      <div class="form-group">
        <label>${this.translations.weekdaysLabel}</label>
        <div class="weekday-checkboxes">
          ${tt.map(e=>{const t=this._editingEntry.weekdays.includes(e);return O`
              <label class="checkbox-label">
                <ha-checkbox
                  .checked=${t}
                  @change=${t=>{const i=t.target.checked,s=[...this._editingEntry.weekdays];if(i&&!s.includes(e))s.push(e);else if(!i){const t=s.indexOf(e);t>-1&&s.splice(t,1)}this._updateEditingEntry({weekdays:s})}}
                ></ha-checkbox>
                ${this.translations.weekdayShortLabels[e]}
              </label>
            `})}
        </div>
      </div>
    `:O``}_renderLevelFields(){if(!this._editingEntry)return O``;const e=this.domain?rt[this.domain]:void 0;return O`
      <div class="form-group">
        <label>${this.translations.stateLabel}</label>
        ${"binary"===e?.levelType?O`
                <ha-select
                  .value=${String(this._editingEntry.level)}
                  .options=${[{value:"0",label:this.translations.levelOff},{value:"1",label:this.translations.levelOn}]}
                  @selected=${e=>{e.stopPropagation();const t=parseInt(e.detail.value,10);this._updateEditingEntry({level:t})}}
                  @closed=${e=>e.stopPropagation()}
                ></ha-select>
              `:O`
                <div class="slider-group">
                  <ha-slider
                    min="0"
                    max="100"
                    .value=${Math.round(100*this._editingEntry.level)}
                    @change=${e=>{const t=Number(e.target.value);this._updateEditingEntry({level:t/100})}}
                  ></ha-slider>
                  <span class="slider-value">${Math.round(100*this._editingEntry.level)}%</span>
                </div>
              `}
      </div>
      ${e?.hasLevel2&&at("LEVEL_2",this.supportedScheduleFields)?O`
              <div class="form-group">
                <label>${this.translations.slat}</label>
                <div class="slider-group">
                  <ha-slider
                    min="0"
                    max="100"
                    .value=${Math.round(100*(this._editingEntry.level_2||0))}
                    @change=${e=>{const t=Number(e.target.value);this._updateEditingEntry({level_2:t/100})}}
                  ></ha-slider>
                  <span class="slider-value"
                    >${Math.round(100*(this._editingEntry.level_2||0))}%</span
                  >
                </div>
              </div>
            `:""}
    `}_renderLockFields(){if(!this._editingEntry)return O``;const e=this._editingEntry.lock_mode||"door_lock",t=[{value:"door_lock",label:this.translations.lockModeDoorLock},{value:"user_permission",label:this.translations.lockModeUserPermission}],i=st.map(e=>({value:e,label:{lock_autorelock_end:this.translations.lockActionLockAutorelockEnd,lock_autorelock_start:this.translations.lockActionLockAutorelockStart,unlock_autorelock_end:this.translations.lockActionUnlockAutorelockEnd,autorelock_end:this.translations.lockActionAutorelockEnd}[e]}));return O`
      <div class="form-group">
        <label>${this.translations.lockMode}</label>
        <ha-select
          .value=${e}
          .options=${t}
          @selected=${e=>{e.stopPropagation();const t=e.detail.value;t&&this._updateEditingEntry("door_lock"===t?{lock_mode:t,lock_action:"lock_autorelock_end",permission:null,level:0}:{lock_mode:t,lock_action:null,permission:"granted",level:1})}}
          @closed=${e=>e.stopPropagation()}
        ></ha-select>
      </div>

      ${"door_lock"===e?O`
              <div class="form-group">
                <label>${this.translations.lockAction}</label>
                <ha-select
                  .value=${this._editingEntry.lock_action||"lock_autorelock_end"}
                  .options=${i}
                  @selected=${e=>{e.stopPropagation();const t=e.detail.value;t&&this._updateEditingEntry({lock_action:t})}}
                  @closed=${e=>e.stopPropagation()}
                ></ha-select>
              </div>
            `:O`
              <div class="form-group">
                <label>${this.translations.lockPermission}</label>
                <ha-select
                  .value=${this._editingEntry.permission||"granted"}
                  .options=${[{value:"granted",label:this.translations.permissionGranted},{value:"not_granted",label:this.translations.permissionNotGranted}]}
                  @selected=${e=>{e.stopPropagation();const t=e.detail.value;t&&this._updateEditingEntry({permission:t})}}
                  @closed=${e=>e.stopPropagation()}
                ></ha-select>
              </div>
            `}
    `}_renderDurationFields(){if(!this._editingEntry)return O``;const e=this.domain?rt[this.domain]:void 0;if(e&&!e.hasDuration)return O``;if(!at("DURATION_BASE",this.supportedScheduleFields))return O``;const t=this._editingEntry.duration?wt(this._editingEntry.duration):null,i=xt(this._editingEntry.duration),s=t?.value??0,a=t?.unit??"s",r=$t(a);return O`
      <div class="form-group">
        <label>${this.translations.duration}</label>
        <label class="checkbox-label permanent-label">
          <ha-checkbox
            .checked=${i}
            @change=${e=>{this._updateEditingEntry(e.target.checked?{duration:yt}:{duration:St(1,a)})}}
          ></ha-checkbox>
          ${this.translations.permanentOn}
        </label>
        <div class="duration-row">
          <input
            type="number"
            min="0"
            max=${r.max}
            step=${r.step}
            .value=${String(s)}
            ?disabled=${i}
            @input=${e=>{const t=parseFloat(e.target.value);!isNaN(t)&&t>0?this._updateEditingEntry({duration:St(t,a)}):this._updateEditingEntry({duration:null})}}
          />
          <ha-select
            .value=${a}
            .disabled=${i}
            .options=${nt.map(e=>({value:e,label:e}))}
            @selected=${e=>{e.stopPropagation();const t=e.detail.value;if(s>0){const e=$t(t),i=Math.min(s,e.max);this._updateEditingEntry({duration:St(i,t)})}}}
            @closed=${e=>e.stopPropagation()}
          ></ha-select>
        </div>
      </div>
    `}_renderRampTimeFields(){if(!this._editingEntry)return O``;const e=this.domain?rt[this.domain]:void 0;if(e&&!e.hasRampTime)return O``;if(!at("RAMP_TIME_BASE",this.supportedScheduleFields))return O``;const t=this._editingEntry.ramp_time?wt(this._editingEntry.ramp_time):null,i=t?.value??0,s=t?.unit??"s",a=$t(s),r=xt(this._editingEntry.ramp_time);return O`
      <div class="form-group">
        <label>${this.translations.rampTime}</label>
        ${r?O`<div class="ramp-permanent-hint">${this.translations.permanentOn}</div>`:""}
        <div class="duration-row">
          <input
            type="number"
            min="0"
            max=${a.max}
            step=${a.step}
            .value=${String(i)}
            @input=${e=>{const t=parseFloat(e.target.value);!isNaN(t)&&t>0?this._updateEditingEntry({ramp_time:St(t,s)}):this._updateEditingEntry({ramp_time:null})}}
          />
          <ha-select
            .value=${s}
            .options=${nt.map(e=>({value:e,label:e}))}
            @selected=${e=>{e.stopPropagation();const t=e.detail.value;if(i>0){const e=$t(t),s=Math.min(i,e.max);this._updateEditingEntry({ramp_time:St(s,t)})}}}
            @closed=${e=>e.stopPropagation()}
          ></ha-select>
        </div>
      </div>
    `}_renderChannelFields(){return this._editingEntry&&this.availableTargetChannels&&Object.keys(this.availableTargetChannels).length>0?O`
        <div class="form-group">
          <label>${this.translations.channels}</label>
          <div class="channel-checkboxes">
            ${Object.entries(this.availableTargetChannels).map(([e,t])=>{const i=this._editingEntry.target_channels.includes(e);return O`
                <label class="checkbox-label">
                  <ha-checkbox
                    .checked=${i}
                    @change=${t=>{const i=t.target.checked,s=[...this._editingEntry.target_channels];if(i&&!s.includes(e))s.push(e);else if(!i){const t=s.indexOf(e);t>-1&&s.splice(t,1)}this._updateEditingEntry({target_channels:s})}}
                  ></ha-checkbox>
                  ${t.name||e}
                </label>
              `})}
          </div>
        </div>
      `:O``}};Ti([he({type:Boolean})],Mi.prototype,"open",void 0),Ti([he({attribute:!1})],Mi.prototype,"entry",void 0),Ti([he()],Mi.prototype,"groupNo",void 0),Ti([he({type:Boolean})],Mi.prototype,"isNewEvent",void 0),Ti([he({attribute:!1})],Mi.prototype,"domain",void 0),Ti([he({attribute:!1})],Mi.prototype,"availableTargetChannels",void 0),Ti([he({attribute:!1})],Mi.prototype,"supportedScheduleFields",void 0),Ti([he({attribute:!1})],Mi.prototype,"translations",void 0),Ti([_e()],Mi.prototype,"_editingEntry",void 0),Ti([_e()],Mi.prototype,"_validationErrors",void 0),Mi=Ti([pi("hmip-device-schedule-editor")],Mi);const Pi={"HmIP-BSL":"device_schedule.device_mode_hint_bsl","HmIP-RGBW":"device_schedule.device_mode_hint_rgbw","HmIP-DLD":"device_schedule.device_mode_hint_lock","HmIP-FLC":"device_schedule.device_mode_hint_lock","HmIP-DLP":"device_schedule.device_mode_hint_lock"};let Li=class extends oe{constructor(){super(...arguments),this.entryId="",this.deviceAddress="",this.deviceName="",this.editable=!0,this._devices=[],this._selectedDevice=null,this._climateData=null,this._deviceData=null,this._selectedProfile="",this._loading=!0,this._saving=!1,this._error="",this._deviceShowEditor=!1,this._deviceIsNewEvent=!1}updated(e){(e.has("entryId")||e.has("deviceAddress"))&&this.entryId&&this._fetchDevices(),e.has("hass")&&this._selectedDevice&&this._deviceData&&this._syncScheduleEnabledFromEntity()}_findScheduleEntityId(){if(!this._selectedDevice||!this.hass?.states)return;const e=this._selectedDevice.channel_address;for(const[t,i]of Object.entries(this.hass.states)){const s=i.attributes;if(s.address===e&&"schedule_enabled"in s)return t}}_syncScheduleEnabledFromEntity(){if(!this._deviceData||!this.hass?.states)return;if(this._scheduleEntityId||(this._scheduleEntityId=this._findScheduleEntityId()),!this._scheduleEntityId)return;const e=this.hass.states[this._scheduleEntityId];if(!e)return;const t=e.attributes.schedule_enabled;t&&JSON.stringify(t)!==JSON.stringify(this._deviceData.schedule_enabled)&&(this._deviceData={...this._deviceData,schedule_enabled:t})}async _fetchDevices(){this._loading=!0,this._error="";try{let e;this._devices=await Re(this.hass,this.entryId),this.deviceAddress&&(e=this._devices.find(e=>e.address===this.deviceAddress)),!e&&this._devices.length>0&&(e=this._devices[0]),e&&(this._selectedDevice=e,await this._loadSchedule(e))}catch(e){this._error=Ee(e)}finally{this._loading=!1}}async _loadSchedule(e){this._loading=!0,this._error="",this._climateData=null,this._deviceData=null;try{if("climate"===e.schedule_type){let t=this._selectedProfile||void 0;if(!t){const i=await Ue(this.hass,this.entryId,e.address);t=i.active_profile,this._selectedProfile=t;const s=Object.keys(i.schedule_data).some(e=>"MONDAY"===e||"TUESDAY"===e||"WEDNESDAY"===e||"THURSDAY"===e||"FRIDAY"===e||"SATURDAY"===e||"SUNDAY"===e);s&&(this._climateData=i)}if(!this._climateData){const i=await Ue(this.hass,this.entryId,e.address,t);this._climateData=i,!this._selectedProfile&&i.active_profile&&(this._selectedProfile=i.active_profile)}}else this._deviceData=await async function(e,t,i){return e.callWS({type:"homematicip_local/config/get_device_schedule",entry_id:t,device_address:i})}(this.hass,this.entryId,e.address)}catch{this._error=this._l("device_schedule.load_failed")}finally{this._loading=!1}}_l(e,t){return Bt(this.hass,e,t)}_handleBack(){this.dispatchEvent(new CustomEvent("back",{bubbles:!0,composed:!0}))}async _handleDeviceSelect(e){e.stopPropagation();const t=e.detail.value;if(!t||t===this._selectedDevice?.address)return;const i=this._devices.find(e=>e.address===t);i&&(this._selectedDevice=i,this._scheduleEntityId=void 0,this._selectedProfile="",this._editingWeekday=void 0,this._copiedSchedule=void 0,this._deviceShowEditor=!1,this._deviceEditingEntry=void 0,this._deviceEditingGroupNo=void 0,this._deviceIsNewEvent=!1,await this._loadSchedule(i))}async _handleProfileChange(e){e.stopPropagation();const t=e.detail.value;if(t&&t!==this._selectedProfile&&(this._selectedProfile=t,this._selectedDevice)){try{await async function(e,t,i,s){return e.callWS({type:"homematicip_local/config/set_climate_active_profile",entry_id:t,device_address:i,profile:s})}(this.hass,this.entryId,this._selectedDevice.address,t)}catch{return void qt(this,{message:this._l("device_schedule.save_failed")})}await this._loadSchedule(this._selectedDevice)}}_onWeekdayClick(e){this._editingWeekday=e.detail.weekday}_onCopySchedule(e){const t=e.detail.weekday;if(!this._climateData)return;const i=this._climateData.schedule_data[t];if(!i)return;const{blocks:s,baseTemperature:a}=_t(i);this._copiedSchedule={weekday:t,blocks:JSON.parse(JSON.stringify(s)),baseTemperature:a}}async _onPasteSchedule(e){const t=e.detail.weekday;if(!this._selectedDevice||!this._copiedSchedule||!this._climateData)return;const i=this._copiedSchedule.baseTemperature??function(e){if(0===e.length)return 20;const t=new Map;for(const i of e){const e=i.endMinutes-i.startMinutes,s=t.get(i.temperature)||0;t.set(i.temperature,s+e)}let i=0,s=20;for(const[e,a]of t.entries())a>i&&(i=a,s=e);return s}(this._copiedSchedule.blocks),s=pt(this._copiedSchedule.blocks,i);if(Dt(s,this._climateData.min_temp??5,this._climateData.max_temp??30.5))qt(this,{message:this._l("device_schedule.invalid_schedule")});else{this._saving=!0;try{const{base_temperature:e,periods:i}=s;await We(this.hass,this.entryId,this._selectedDevice.address,this._selectedProfile,t,e,i.map(e=>({...e}))),qt(this,{message:this._l("device_schedule.save_success")}),await this._loadSchedule(this._selectedDevice)}catch{qt(this,{message:this._l("device_schedule.save_failed")})}finally{this._saving=!1}}}async _onSaveSchedule(e){if(!this._selectedDevice||!this._climateData)return;const t=this._selectedDevice,i=this._selectedProfile,s=e.detail.days.map(e=>({weekday:e.weekday,data:pt(e.blocks,e.baseTemperature)})),a=this._climateData.min_temp??5,r=this._climateData.max_temp??30.5;if(s.some(({data:e})=>Dt(e,a,r)))qt(this,{message:this._l("device_schedule.invalid_schedule")});else{this._saving=!0;try{for(const{weekday:e,data:a}of s)await We(this.hass,this.entryId,t.address,i,e,a.base_temperature,a.periods.map(e=>({...e})));qt(this,{message:this._l("device_schedule.save_success")}),this._editingWeekday=void 0,await this._loadSchedule(t)}catch{qt(this,{message:this._l("device_schedule.save_failed")})}finally{this._saving=!1}}}_onValidationFailed(e){qt(this,{message:this._l("device_schedule.invalid_schedule",{error:e.detail.error})})}_onEditorClosed(){this._editingWeekday=void 0}async _handleReload(){if(this._selectedDevice)try{await async function(e,t,i){return e.callWS({type:"homematicip_local/config/reload_device_config",entry_id:t,device_address:i})}(this.hass,this.entryId,this._selectedDevice.address),qt(this,{message:this._l("device_schedule.reload_success")}),await this._loadSchedule(this._selectedDevice)}catch{qt(this,{message:this._l("device_schedule.reload_failed")})}}async _handleExport(){const e=this._climateData?.schedule_data??this._deviceData?.schedule_data;if(!e)return;const t=JSON.stringify(e,null,2),i=new Blob([t],{type:"application/json"}),s=URL.createObjectURL(i),a=document.createElement("a");a.href=s;const r=this._selectedDevice?.address.replace(/:/g,"_")??"schedule";a.download=`${r}_schedule.json`,a.click(),URL.revokeObjectURL(s)}async _handleImport(){const e=document.createElement("input");e.type="file",e.accept=".json",e.onchange=async()=>{const t=e.files?.[0],i=this._selectedDevice;if(t&&i)try{const e=JSON.parse(await Mt(t));"climate"===i.schedule_type?await this._importClimateSchedule(i,e):await this._importDeviceSchedule(i,e)}catch(e){qt(this,{message:this._l(e instanceof Tt?"common.file_too_large":"device_schedule.import_failed")})}},e.click()}_confirmImport(e){return Zt(0,{title:this._l("device_schedule.import_confirm_title"),text:e,confirmText:this._l("device_schedule.import"),dismissText:this._l("common.cancel")})}async _importClimateSchedule(e,t){const i=this.entryId,s=this._selectedProfile,a=this._climateData?.min_temp??5,r=this._climateData?.max_temp??30.5,n=t;if(function(e){if(!e||"object"!=typeof e)return{key:"scheduleMustBeObject"};const t=e,i=["MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY","SUNDAY"];for(const e of i){if(!(e in t))return{key:"missingWeekday",params:{weekday:e}};const i=t[e];if(!i||"object"!=typeof i)return{key:"invalidWeekdayData",params:{weekday:e}};const s=i;if(!It(s))return{key:"invalidWeekdayData",params:{weekday:e}};const a=Dt(s);if(a)return{key:"weekdayValidationError",params:{weekday:e},nested:a}}return null}(t)||tt.some(e=>Dt(n[e],a,r)))throw new Error("The file holds no valid schedule for this device");if(await this._confirmImport(this._l("device_schedule.import_confirm_climate",{device:e.name,profile:s}))){this._saving=!0;try{for(const t of tt){const{base_temperature:a,periods:r}=n[t];await We(this.hass,i,e.address,s,t,a,r.map(e=>({...e})))}qt(this,{message:this._l("device_schedule.import_success")})}finally{this._saving=!1,await this._loadSchedule(e)}}}async _importDeviceSchedule(e,t){const i=t?.entries;if(!Pt(s=i)||!Object.values(s).every(Pt))throw new Error("The file holds no schedule entries");var s;const a=this.entryId,r=this._buildDeviceListTranslations(),n=function(e,t){return Object.values(e).filter(Pt).flatMap(e=>{const i=[];if(e.lock_action&&i.push(Lt(t.lockActions,e.lock_action)),e.permission&&i.push(`${t.permission}: ${Lt(t.permissions,e.permission)}`),0===i.length)return[];const s=[zt(e.weekdays).map(e=>Lt(t.weekdays,e)).join(", "),String(e.time??""),e.condition&&"fixed_time"!==e.condition?Lt(t.conditions,e.condition):""].filter(Boolean),a=zt(e.target_channels).map(String).join(", ");return[`${s.join(" ")}: ${i.join(", ")}${a?` (${a})`:""}`]})}(i,{weekdays:r.weekdayShortLabels,conditions:r.conditionLabels,lockActions:{lock_autorelock_end:this._l("device_schedule.lock_action_lock_autorelock_end"),lock_autorelock_start:this._l("device_schedule.lock_action_lock_autorelock_start"),unlock_autorelock_end:this._l("device_schedule.lock_action_unlock_autorelock_end"),autorelock_end:this._l("device_schedule.lock_action_autorelock_end")},permissions:{granted:this._l("device_schedule.permission_granted"),not_granted:this._l("device_schedule.permission_not_granted")},permission:this._l("device_schedule.lock_permission")}),o=this._l("device_schedule.import_confirm_text",{device:e.name,count:Object.keys(i).length});await this._confirmImport(n.length>0?`${o}\n\n${[this._l("device_schedule.import_lock_entries"),...n].join("\n")}`:o)&&(await Be(this.hass,a,e.address,t),qt(this,{message:this._l("device_schedule.import_success")}),await this._loadSchedule(e))}_buildGridTranslations(){return{weekdayShortLabels:{MONDAY:this._l("device_schedule.weekdays").split(",")[0],TUESDAY:this._l("device_schedule.weekdays").split(",")[1],WEDNESDAY:this._l("device_schedule.weekdays").split(",")[2],THURSDAY:this._l("device_schedule.weekdays").split(",")[3],FRIDAY:this._l("device_schedule.weekdays").split(",")[4],SATURDAY:this._l("device_schedule.weekdays").split(",")[5],SUNDAY:this._l("device_schedule.weekdays").split(",")[6]},weekdayLongLabels:{MONDAY:this._l("device_schedule.weekday_monday"),TUESDAY:this._l("device_schedule.weekday_tuesday"),WEDNESDAY:this._l("device_schedule.weekday_wednesday"),THURSDAY:this._l("device_schedule.weekday_thursday"),FRIDAY:this._l("device_schedule.weekday_friday"),SATURDAY:this._l("device_schedule.weekday_saturday"),SUNDAY:this._l("device_schedule.weekday_sunday")},clickToEdit:this._l("device_schedule.click_to_edit"),copySchedule:this._l("device_schedule.copy_schedule"),pasteSchedule:this._l("device_schedule.paste_schedule")}}_buildEditorTranslations(){const e=this._l("device_schedule.weekdays").split(",");return{weekdayShortLabels:{MONDAY:e[0],TUESDAY:e[1],WEDNESDAY:e[2],THURSDAY:e[3],FRIDAY:e[4],SATURDAY:e[5],SUNDAY:e[6]},weekdayLongLabels:{MONDAY:this._l("device_schedule.weekday_monday"),TUESDAY:this._l("device_schedule.weekday_tuesday"),WEDNESDAY:this._l("device_schedule.weekday_wednesday"),THURSDAY:this._l("device_schedule.weekday_thursday"),FRIDAY:this._l("device_schedule.weekday_friday"),SATURDAY:this._l("device_schedule.weekday_saturday"),SUNDAY:this._l("device_schedule.weekday_sunday")},edit:this._l("device_schedule.edit"),cancel:this._l("common.cancel"),save:this._l("device_schedule.save"),saveAll:this._l("device_schedule.save_all"),discard:this._l("device_schedule.discard"),keepEditing:this._l("device_schedule.keep_editing"),unsavedChanges:this._l("device_schedule.unsaved_changes"),confirmDiscardChanges:this._l("device_schedule.confirm_discard_changes"),addTimeBlock:this._l("device_schedule.add_time_block"),from:this._l("device_schedule.from"),to:this._l("device_schedule.to"),baseTemperature:this._l("device_schedule.base_temperature"),baseTemperatureDescription:this._l("device_schedule.base_temperature_description"),temperaturePeriods:this._l("device_schedule.temperature_periods"),editSlot:this._l("device_schedule.edit_slot"),saveSlot:this._l("device_schedule.save_slot"),cancelSlotEdit:this._l("device_schedule.cancel_slot_edit"),removeSlot:this._l("device_schedule.remove_slot"),close:this._l("common.close"),undoShortcut:this._l("device_schedule.undo_shortcut"),redoShortcut:this._l("device_schedule.redo_shortcut"),warningsTitle:this._l("device_schedule.warnings_title"),validationMessages:{blockEndBeforeStart:this._l("device_schedule.validation_block_end_before_start"),blockZeroDuration:this._l("device_schedule.validation_block_zero_duration"),invalidStartTime:this._l("device_schedule.validation_invalid_start_time"),invalidEndTime:this._l("device_schedule.validation_invalid_end_time"),temperatureOutOfRange:this._l("device_schedule.validation_temp_out_of_range"),invalidSlotCount:this._l("device_schedule.validation_invalid_slot_count"),invalidSlotKey:this._l("device_schedule.validation_invalid_slot_key"),missingSlot:this._l("device_schedule.validation_missing_slot"),slotMissingValues:this._l("device_schedule.validation_slot_missing_values"),slotTimeBackwards:this._l("device_schedule.validation_slot_time_backwards"),slotTimeExceedsDay:this._l("device_schedule.validation_slot_time_exceeds_day"),lastSlotMustEnd:this._l("device_schedule.validation_last_slot_must_end"),scheduleMustBeObject:this._l("device_schedule.validation_schedule_must_be_object"),missingWeekday:this._l("device_schedule.validation_missing_weekday"),invalidWeekdayData:this._l("device_schedule.validation_invalid_weekday_data"),weekdayValidationError:this._l("device_schedule.validation_weekday_error")}}}render(){return this._loading&&0===this._devices.length?O`<div class="loading">${this._l("common.loading")}</div>`:this._error&&0===this._devices.length?O`<div class="error">
        ${this._error}
        <br />
        <ha-button outlined @click=${this._fetchDevices}> ${this._l("common.retry")} </ha-button>
      </div>`:O`
      <ha-icon-button
        class="back-button"
        .path=${"M20,11V13H8L13.5,18.5L12.08,19.92L4.16,12L12.08,4.08L13.5,5.5L8,11H20Z"}
        @click=${this._handleBack}
        .label=${this._l("common.back")}
      ></ha-icon-button>

      <div class="schedule-header">
        <h2>${this._l("device_schedule.title")}</h2>

        <div class="device-selector">
          <ha-select
            .label=${this._l("device_schedule.select_device")}
            .value=${this._selectedDevice?.address??""}
            .options=${[...this._devices].sort((e,t)=>e.name.localeCompare(t.name)).map(e=>({value:e.address,label:`${e.name} (${e.model}) - ${this._l(`device_schedule.schedule_type_${e.schedule_type}`)}`}))}
            @selected=${this._handleDeviceSelect}
            @closed=${e=>e.stopPropagation()}
          ></ha-select>
        </div>
        ${this._selectedDevice&&Pi[this._selectedDevice.model]?O`<ha-alert alert-type="info">
                ${this._l(Pi[this._selectedDevice.model])}
              </ha-alert>`:j}
      </div>

      ${0===this._devices.length?O`<div class="empty-state">${this._l("device_schedule.no_devices")}</div>`:j}
      ${this._selectedDevice&&this._loading?O`<div class="loading">${this._l("common.loading")}</div>`:j}
      ${this._error&&this._selectedDevice?O`<div class="error">
              ${this._error}
              <br />
              <ha-button outlined @click=${()=>this._loadSchedule(this._selectedDevice)}>
                ${this._l("common.retry")}
              </ha-button>
            </div>`:j}
      ${"climate"===this._selectedDevice?.schedule_type&&this._climateData?this._renderClimateSchedule():j}
      ${"default"===this._selectedDevice?.schedule_type&&this._deviceData?this._renderDeviceSchedule():j}
    `}_renderClimateSchedule(){const e=this._climateData,t=e.schedule_data,i=[...e.available_profiles].sort((e,t)=>e.localeCompare(t,void 0,{numeric:!0})),s=function(e){if(null!=e)return`P${e}`}(e.device_active_profile_index);return O`
      <div class="schedule-content">
        <div class="toolbar">
          <div class="profile-selector">
            <ha-select
              .label=${this._l("device_schedule.profile")}
              .value=${this._selectedProfile}
              .options=${i.map(e=>({value:e,label:e===s?`${e} (${this._l("device_schedule.active_profile")})`:e}))}
              @selected=${this._handleProfileChange}
              @closed=${e=>e.stopPropagation()}
            ></ha-select>
          </div>
          <div class="toolbar-actions">
            <ha-button outlined @click=${this._handleExport}>
              ${this._l("device_schedule.export")}
            </ha-button>
            ${this.editable?O`
                    <ha-button outlined data-action="import" @click=${this._handleImport}>
                      ${this._l("device_schedule.import")}
                    </ha-button>
                    <ha-button outlined @click=${this._handleReload}>
                      ${this._l("device_schedule.reload")}
                    </ha-button>
                  `:j}
          </div>
        </div>

        <div class="climate-grid-container">
          <hmip-schedule-grid
            .scheduleData=${t}
            .editable=${this.editable}
            .showTemperature=${!0}
            .showGradient=${!1}
            temperatureUnit="°C"
            hourFormat="24"
            .translations=${this._buildGridTranslations()}
            .copiedWeekday=${this._copiedSchedule?.weekday}
            .editorOpen=${!!this._editingWeekday}
            .currentProfile=${this._selectedProfile}
            @weekday-click=${this._onWeekdayClick}
            @copy-schedule=${this._onCopySchedule}
            @paste-schedule=${this._onPasteSchedule}
          ></hmip-schedule-grid>
        </div>

        <hmip-schedule-editor
          .open=${!!this._editingWeekday}
          .weekday=${this._editingWeekday}
          .scheduleData=${t}
          .minTemp=${e.min_temp??5}
          .maxTemp=${e.max_temp??30.5}
          .tempStep=${e.step??.5}
          temperatureUnit="°C"
          hourFormat="24"
          .translations=${this._buildEditorTranslations()}
          @save-schedule=${this._onSaveSchedule}
          @validation-failed=${this._onValidationFailed}
          @editor-closed=${this._onEditorClosed}
        ></hmip-schedule-editor>
      </div>

      ${this._saving?O`<div class="saving-overlay">${this._l("device_schedule.saving")}</div>`:j}
    `}_onDeviceAddEvent(){if(!this._deviceData)return;const e=this._deviceData.schedule_data?.entries??{},t=this._deviceData.max_entries;if(t&&Object.keys(e).length>=t)return void qt(this,{message:this._l("device_schedule.max_entries",{max:t})});const i=function(e){const t={weekdays:[],time:"00:00",condition:"fixed_time",astro_type:null,astro_offset_minutes:0,target_channels:[],level:0,level_2:null,duration:null,ramp_time:null,lock_mode:null,lock_action:null,permission:null};return"cover"===e&&(t.level_2=0),"lock"===e&&(t.lock_mode="door_lock",t.lock_action="lock_autorelock_end"),t}(this._deviceData.schedule_domain??void 0),s=this._deviceData.available_target_channels;if(s){const e=Object.keys(s)[0];e&&(i.target_channels=[e])}const a=Object.keys(e).map(e=>parseInt(e,10)),r=a.length>0?Math.max(...a):0;this._deviceEditingGroupNo=String(r+1),this._deviceEditingEntry={...i},this._deviceIsNewEvent=!0,this._deviceShowEditor=!0}_onDeviceEditEvent(e){const t=e.detail.entry;this._deviceEditingGroupNo=t.groupNo,this._deviceEditingEntry={...t},this._deviceIsNewEvent=!1,this._deviceShowEditor=!0}async _onDeviceDeleteEvent(e){if(!confirm(this._l("device_schedule.confirm_delete")))return;if(!this._deviceData||!this._selectedDevice)return;const t={...this._deviceData.schedule_data?.entries??{}};delete t[e.detail.entry.groupNo],this._saving=!0;try{await Be(this.hass,this.entryId,this._selectedDevice.address,{entries:At(t)}),qt(this,{message:this._l("device_schedule.save_success")}),await this._loadSchedule(this._selectedDevice)}catch{qt(this,{message:this._l("device_schedule.save_failed")})}finally{this._saving=!1}}async _onDeviceSaveEvent(e){if(!this._deviceData||!this._selectedDevice)return;const{entry:t,groupNo:i}=e.detail,s={...this._deviceData.schedule_data?.entries??{},[i]:t};this._saving=!0,this._deviceShowEditor=!1,this._deviceEditingEntry=void 0,this._deviceEditingGroupNo=void 0,this._deviceIsNewEvent=!1;try{await Be(this.hass,this.entryId,this._selectedDevice.address,{entries:At(s)}),qt(this,{message:this._l("device_schedule.save_success")}),await this._loadSchedule(this._selectedDevice)}catch{qt(this,{message:this._l("device_schedule.save_failed")})}finally{this._saving=!1}}_onDeviceEditorClosed(){this._deviceShowEditor=!1,this._deviceEditingEntry=void 0,this._deviceEditingGroupNo=void 0,this._deviceIsNewEvent=!1}async _handleScheduleEnabledToggle(e){if(!this._selectedDevice||!this._deviceData||null===this._deviceData.schedule_enabled)return;const t=!this._deviceData.schedule_enabled[e];this._saving=!0;try{await async function(e,t,i,s,a){const r={type:"homematicip_local/config/set_schedule_enabled",entry_id:t,device_address:i,enabled:s};return void 0!==a&&(r.channel_key=a),e.callWS(r)}(this.hass,this.entryId,this._selectedDevice.address,t,e),qt(this,{message:this._l(t?"device_schedule.weekly_program_enabled_toast":"device_schedule.weekly_program_disabled_toast")}),await this._loadSchedule(this._selectedDevice)}catch{qt(this,{message:this._l("device_schedule.weekly_program_enable_failed")})}finally{this._saving=!1}}_buildDeviceListTranslations(){const e=this._l("device_schedule.weekdays").split(",");return{weekdayShortLabels:{MONDAY:e[0],TUESDAY:e[1],WEDNESDAY:e[2],THURSDAY:e[3],FRIDAY:e[4],SATURDAY:e[5],SUNDAY:e[6]},condition:this._l("device_schedule.condition"),time:this._l("device_schedule.time"),weekdays:this._l("device_schedule.weekdays_label"),duration:this._l("device_schedule.duration"),state:this._l("device_schedule.level"),addEvent:this._l("device_schedule.add_event"),editEvent:this._l("device_schedule.edit_event"),deleteEvent:this._l("device_schedule.delete_event"),slat:this._l("device_schedule.slat"),noScheduleEvents:this._l("device_schedule.no_schedule_data"),loading:this._l("common.loading"),conditionLabels:{fixed_time:this._l("device_schedule.condition_fixed_time"),astro:this._l("device_schedule.condition_astro"),fixed_if_before_astro:this._l("device_schedule.condition_fixed_if_before_astro"),astro_if_before_fixed:this._l("device_schedule.condition_astro_if_before_fixed"),fixed_if_after_astro:this._l("device_schedule.condition_fixed_if_after_astro"),astro_if_after_fixed:this._l("device_schedule.condition_astro_if_after_fixed"),earliest:this._l("device_schedule.condition_earliest"),latest:this._l("device_schedule.condition_latest")},levelOn:this._l("device_schedule.level_on"),levelOff:this._l("device_schedule.level_off"),permanentOn:this._l("device_schedule.permanent_on"),showMore:this._l("device_schedule.show_more"),showLess:this._l("device_schedule.show_less"),conditionSummaryLabels:{sunrise:this._l("device_schedule.astro_sunrise"),sunset:this._l("device_schedule.astro_sunset"),or:this._l("device_schedule.or"),ifBefore:this._l("device_schedule.if_before"),ifAfter:this._l("device_schedule.if_after")},lockActionLockAutorelockEnd:this._l("device_schedule.lock_action_lock_autorelock_end"),lockActionLockAutorelockStart:this._l("device_schedule.lock_action_lock_autorelock_start"),lockActionUnlockAutorelockEnd:this._l("device_schedule.lock_action_unlock_autorelock_end"),lockActionAutorelockEnd:this._l("device_schedule.lock_action_autorelock_end"),permissionGranted:this._l("device_schedule.permission_granted"),permissionNotGranted:this._l("device_schedule.permission_not_granted")}}_buildDeviceEditorTranslations(){const e=this._l("device_schedule.weekdays").split(",");return{weekdayShortLabels:{MONDAY:e[0],TUESDAY:e[1],WEDNESDAY:e[2],THURSDAY:e[3],FRIDAY:e[4],SATURDAY:e[5],SUNDAY:e[6]},addEvent:this._l("device_schedule.add_event"),editEvent:this._l("device_schedule.edit_event"),cancel:this._l("common.cancel"),save:this._l("device_schedule.save"),time:this._l("device_schedule.time"),condition:this._l("device_schedule.condition"),weekdaysLabel:this._l("device_schedule.weekdays_label"),stateLabel:this._l("device_schedule.level"),duration:this._l("device_schedule.duration"),rampTime:this._l("device_schedule.ramp_time"),channels:this._l("device_schedule.target_channel"),levelOn:this._l("device_schedule.level_on"),levelOff:this._l("device_schedule.level_off"),permanentOn:this._l("device_schedule.permanent_on"),slat:this._l("device_schedule.slat"),astroSunrise:this._l("device_schedule.astro_sunrise"),astroSunset:this._l("device_schedule.astro_sunset"),astroOffset:this._l("device_schedule.astro_offset"),confirmDelete:this._l("device_schedule.confirm_delete"),invalidTime:this._l("device_schedule.invalid_time"),conditionLabels:{fixed_time:this._l("device_schedule.condition_fixed_time"),astro:this._l("device_schedule.condition_astro"),fixed_if_before_astro:this._l("device_schedule.condition_fixed_if_before_astro"),astro_if_before_fixed:this._l("device_schedule.condition_astro_if_before_fixed"),fixed_if_after_astro:this._l("device_schedule.condition_fixed_if_after_astro"),astro_if_after_fixed:this._l("device_schedule.condition_astro_if_after_fixed"),earliest:this._l("device_schedule.condition_earliest"),latest:this._l("device_schedule.condition_latest")},lockMode:this._l("device_schedule.lock_mode"),lockModeDoorLock:this._l("device_schedule.lock_mode_door_lock"),lockModeUserPermission:this._l("device_schedule.lock_mode_user_permission"),lockAction:this._l("device_schedule.lock_action"),lockActionLockAutorelockEnd:this._l("device_schedule.lock_action_lock_autorelock_end"),lockActionLockAutorelockStart:this._l("device_schedule.lock_action_lock_autorelock_start"),lockActionUnlockAutorelockEnd:this._l("device_schedule.lock_action_unlock_autorelock_end"),lockActionAutorelockEnd:this._l("device_schedule.lock_action_autorelock_end"),lockPermission:this._l("device_schedule.lock_permission"),permissionGranted:this._l("device_schedule.permission_granted"),permissionNotGranted:this._l("device_schedule.permission_not_granted")}}_renderDeviceSchedule(){const e=this._deviceData,t=e.schedule_data,i=t?.entries??{},s=Object.keys(i).length,a=e.schedule_domain??void 0,r=e.available_target_channels;return O`
      <div class="schedule-content">
        <div class="toolbar">
          <div class="schedule-info">
            ${this._l("device_schedule.entries",{count:s})} |
            ${this._l("device_schedule.max_entries",{max:e.max_entries})}
            ${e.schedule_domain?O` | ${e.schedule_domain}`:j}
          </div>
          <div class="toolbar-actions">
            <ha-button outlined @click=${this._handleExport}>
              ${this._l("device_schedule.export")}
            </ha-button>
            ${this.editable?O`
                    <ha-button outlined data-action="import" @click=${this._handleImport}>
                      ${this._l("device_schedule.import")}
                    </ha-button>
                    <ha-button outlined @click=${this._handleReload}>
                      ${this._l("device_schedule.reload")}
                    </ha-button>
                  `:j}
          </div>
        </div>

        ${null!==e.schedule_enabled?O`<div class="schedule-enabled-bar">
                <span class="schedule-enabled-title"
                  >${this._l("device_schedule.weekly_program")}:</span
                >
                <div class="channel-chips">
                  ${Object.entries(e.schedule_enabled).map(([t,i])=>{const s=1===Object.keys(e.schedule_enabled).length?this._l(i?"device_schedule.schedule_enabled":"device_schedule.schedule_disabled"):e.available_target_channels?.[t]?.name??t;return O` <button
                      class="channel-chip ${i?"active":"inactive"}"
                      .disabled=${!this.editable||this._saving}
                      @click=${()=>this._handleScheduleEnabledToggle(t)}
                      title="${e.available_target_channels?.[t]?.name??t}: ${this._l(i?"device_schedule.weekly_program_enabled":"device_schedule.weekly_program_disabled")}"
                    >
                      ${s}
                    </button>`})}
                </div>
              </div>`:j}

        <div class="device-schedule-container">
          <hmip-device-schedule-list
            .scheduleData=${i}
            .domain=${a}
            .editable=${this.editable}
            .translations=${this._buildDeviceListTranslations()}
            @add-event=${this._onDeviceAddEvent}
            @edit-event=${this._onDeviceEditEvent}
            @delete-event=${this._onDeviceDeleteEvent}
          ></hmip-device-schedule-list>
        </div>

        <hmip-device-schedule-editor
          .open=${this._deviceShowEditor}
          .entry=${this._deviceEditingEntry}
          .groupNo=${this._deviceEditingGroupNo}
          .isNewEvent=${this._deviceIsNewEvent}
          .domain=${a}
          .availableTargetChannels=${r}
          .supportedScheduleFields=${e.supported_schedule_fields}
          .translations=${this._buildDeviceEditorTranslations()}
          @save-event=${this._onDeviceSaveEvent}
          @editor-closed=${this._onDeviceEditorClosed}
        ></hmip-device-schedule-editor>
      </div>

      ${this._saving?O`<div class="saving-overlay">${this._l("device_schedule.saving")}</div>`:j}
    `}static{this.styles=[Se,n`
      .schedule-header {
        margin-bottom: 16px;
      }

      .schedule-header h2 {
        margin: 8px 0 12px;
        font-size: 20px;
        font-weight: 400;
      }

      .device-selector ha-select {
        width: 100%;
      }

      .schedule-header ha-alert {
        margin-top: 8px;
      }

      .schedule-content {
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 8px;
        overflow: hidden;
      }

      .toolbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 16px;
        background: var(--secondary-background-color, #fafafa);
        border-bottom: 1px solid var(--divider-color, #e0e0e0);
        flex-wrap: wrap;
        gap: 8px;
      }

      .profile-selector {
        display: flex;
        align-items: center;
        gap: 8px;
      }

      .profile-selector label {
        font-size: 14px;
        font-weight: 500;
      }

      .profile-selector ha-select {
        min-width: 150px;
      }

      .toolbar-actions {
        display: flex;
        gap: 8px;
      }

      .schedule-info {
        font-size: 14px;
        color: var(--secondary-text-color);
      }

      .climate-grid-container {
        padding: 16px;
      }

      .saving-overlay {
        text-align: center;
        padding: 12px;
        color: var(--secondary-text-color);
        font-style: italic;
      }

      .schedule-enabled-bar {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 12px 16px;
        border-bottom: 1px solid var(--divider-color, #e0e0e0);
        flex-wrap: wrap;
      }

      .schedule-enabled-title {
        font-size: 13px;
        font-weight: 500;
        color: var(--secondary-text-color);
        white-space: nowrap;
      }

      .channel-chips {
        display: flex;
        gap: 4px;
        flex-wrap: wrap;
      }

      .channel-chip {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-width: 28px;
        padding: 4px 8px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 500;
        line-height: 1;
        border: none;
        cursor: pointer;
        transition:
          background-color 0.2s,
          opacity 0.2s;
      }

      .channel-chip.active {
        background-color: var(--primary-color);
        color: var(--text-primary-color);
      }

      .channel-chip.inactive {
        background-color: var(--divider-color);
        color: var(--disabled-text-color, var(--secondary-text-color));
        opacity: 0.6;
      }

      .channel-chip:hover:not([disabled]) {
        opacity: 0.8;
      }

      .channel-chip[disabled] {
        cursor: not-allowed;
        opacity: 0.4;
      }

      .device-schedule-container {
        padding: 16px;
      }

      @media (max-width: 600px) {
        .toolbar {
          flex-direction: column;
          align-items: stretch;
        }

        .toolbar-actions {
          flex-wrap: wrap;
        }
      }
    `]}};var zi;e([he({attribute:!1})],Li.prototype,"hass",void 0),e([he()],Li.prototype,"entryId",void 0),e([he()],Li.prototype,"deviceAddress",void 0),e([he()],Li.prototype,"deviceName",void 0),e([he({type:Boolean})],Li.prototype,"editable",void 0),e([_e()],Li.prototype,"_devices",void 0),e([_e()],Li.prototype,"_selectedDevice",void 0),e([_e()],Li.prototype,"_climateData",void 0),e([_e()],Li.prototype,"_deviceData",void 0),e([_e()],Li.prototype,"_selectedProfile",void 0),e([_e()],Li.prototype,"_editingWeekday",void 0),e([_e()],Li.prototype,"_copiedSchedule",void 0),e([_e()],Li.prototype,"_loading",void 0),e([_e()],Li.prototype,"_saving",void 0),e([_e()],Li.prototype,"_error",void 0),e([_e()],Li.prototype,"_deviceEditingEntry",void 0),e([_e()],Li.prototype,"_deviceEditingGroupNo",void 0),e([_e()],Li.prototype,"_deviceShowEditor",void 0),e([_e()],Li.prototype,"_deviceIsNewEvent",void 0),Li=e([we("hm-device-schedule")],Li);let Ni=class extends oe{constructor(){super(...arguments),this.entryId="",this.address="",this._state="idle",this._stale=!1,this._error="",this._loadedFor=""}static{zi=this}loadModule(e){return import(e)}updated(e){e.has("entryId")&&this.entryId&&this.entryId!==this._loadedFor&&this._load(this.entryId),this._syncEditor()}async _load(e){this._loadedFor=e,this._state="loading",this._error="",this._stale=!1,this._editor?.remove(),this._editor=void 0;try{const t=await Oe(this.hass,e);if(e!==this._loadedFor)return;if(!t.available||!t.module_url)return void(this._state="unavailable");const i=void 0!==customElements.get("loom-device-editor");if(await this.loadModule(t.module_url),e!==this._loadedFor)return;if(!customElements.get("loom-device-editor"))throw new Error("the module did not define <loom-device-editor>");i&&void 0!==zi.definedFrom||(zi.definedFrom=t.module_url),this._stale=zi.definedFrom!==t.module_url}catch(t){if(e!==this._loadedFor)return;return this._error=Ee(t),void(this._state="failed")}this._mountEditor(e),this._state="ready"}_mountEditor(e){const t=this.renderRoot.querySelector(".editor-host");if(!t)return;const i=document.createElement("loom-device-editor");i.transport=function(e,t){return{request:i=>async function(e,t,i){const s={type:"homematicip_local/loom/editor/request",entry_id:t,method:i.method,path:i.path,query:i.query,headers:i.headers};void 0!==i.body&&(s.body=i.body);try{return await e.callWS(s)}catch(e){throw function(e){if(e instanceof Error)return e;const t=new Error(Ee(e));return t.cause=e,t}(e)}}(e(),t,i),subscribe:i=>function(e,t,i){const s=e.connection;if(!s)return()=>{};let a=!1,r=null;const n=()=>i({...Ve});return async function(e,t,i){if(!e.connection)throw new Error("Home Assistant offers no WebSocket connection");return e.connection.subscribeMessage(i,{type:"homematicip_local/loom/editor/subscribe",entry_id:t})}(e,t,i).then(e=>{a?e().catch(()=>{}):(r=e,s.addEventListener("ready",n))},e=>{}),()=>{a=!0,s.removeEventListener("ready",n);const e=r;r=null,e&&e().catch(()=>{})}}(e(),t,i)}}(()=>this.hass,e),i.skin="ha",this._editor=i,this._locale=void 0,this._dark=void 0,this._syncEditor(),t.append(i)}_syncEditor(){const e=this._editor;if(!e)return;e.address!==this.address&&(e.address=this.address),e.channel=this.channel,e.sub=this.sub,e.link=this.link??null,e.linkWizard=this.linkWizard??null;const t=this.hass.config.language;t!==this._locale&&(e.locale=t,this._locale=t);const i=this.hass.themes?.darkMode??!1;i!==this._dark&&(e.dark=i,this._dark=i)}_l(e,t){return Bt(this.hass,e,t)}_renderStatus(){switch(this._state){case"loading":return O`<div class="loading">${this._l("loom_editor.loading")}</div>`;case"unavailable":return O`<div class="empty-state">${this._l("loom_editor.unavailable")}</div>`;case"failed":return O`<div class="error">
          ${this._l("loom_editor.load_failed",{error:this._error})}
        </div>`;case"ready":return this._stale?O`<ha-alert alert-type="warning" class="stale">
              ${this._l("loom_editor.reload_hint")}
              <ha-button slot="action" @click=${()=>this.reloadPage()}>
                ${this._l("loom_editor.reload")}
              </ha-button>
            </ha-alert>`:j;default:return j}}reloadPage(){window.location.reload()}render(){return O`${this._renderStatus()}
      <div class="editor-host"></div>`}static{this.styles=[Se,n`
      :host {
        display: block;
      }
    `]}};e([he({attribute:!1})],Ni.prototype,"hass",void 0),e([he()],Ni.prototype,"entryId",void 0),e([he()],Ni.prototype,"address",void 0),e([he({attribute:!1})],Ni.prototype,"channel",void 0),e([he()],Ni.prototype,"sub",void 0),e([he({attribute:!1})],Ni.prototype,"link",void 0),e([he()],Ni.prototype,"linkWizard",void 0),e([_e()],Ni.prototype,"_state",void 0),e([_e()],Ni.prototype,"_stale",void 0),e([_e()],Ni.prototype,"_error",void 0),Ni=zi=e([we("hm-loom-device-editor")],Ni);let Ri=class extends oe{constructor(){super(...arguments),this.items=[]}_handleClick(e){e.view&&this.dispatchEvent(new CustomEvent("breadcrumb-navigate",{detail:{view:e.view,...e.detail},bubbles:!0,composed:!0}))}render(){return this.items.length<=1?j:O`
      <nav class="breadcrumb" aria-label="Navigation">
        ${this.items.map((e,t)=>O`
            ${t>0?O`<span class="separator" aria-hidden="true">›</span>`:j}
            ${t===this.items.length-1?O`<span class="current" aria-current="page">${e.label}</span>`:O`<a
                  class="link"
                  href="#"
                  @click=${t=>{t.preventDefault(),this._handleClick(e)}}
                  >${e.label}</a
                >`}
          `)}
      </nav>
    `}static{this.styles=n`
    .breadcrumb {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 4px;
      font-size: 13px;
      padding: 4px 0 8px;
      color: var(--secondary-text-color);
    }

    .link {
      color: var(--primary-color, #03a9f4);
      text-decoration: none;
      cursor: pointer;
    }

    .link:hover {
      text-decoration: underline;
    }

    .link:focus-visible {
      outline: 2px solid var(--primary-color, #03a9f4);
      outline-offset: 2px;
      border-radius: 2px;
    }

    .separator {
      color: var(--secondary-text-color);
      user-select: none;
    }

    .current {
      color: var(--primary-text-color);
      font-weight: 500;
    }

    @media (max-width: 600px) {
      .breadcrumb {
        font-size: 12px;
      }
    }
  `}};function Ui(e){const t=e.lastIndexOf(":");return t<0?e:e.slice(0,t)}function Wi(e){try{return decodeURIComponent(e)}catch{return null}}var Bi;e([he({attribute:!1})],Ri.prototype,"items",void 0),Ri=e([we("hm-breadcrumb")],Ri);const Fi=new Set(["unavailable","daemon_error"]),Vi=new Set(["device-detail","channel-config","change-history","device-links","link-config","add-link","device-schedule"]),Oi=["CCU"];let Hi=class extends oe{constructor(){super(...arguments),this.narrow=!1,this._tab="devices",this._view="device-list",this._entryId="",this._entries=[],this._selectedDevice="",this._selectedInterfaceId="",this._selectedChannel="",this._selectedChannelType="",this._selectedParamsetKey="MASTER",this._selectedDeviceName="",this._selectedSenderAddress="",this._selectedReceiverAddress="",this._senderDeviceName="",this._senderDeviceModel="",this._senderChannelTypeLabel="",this._receiverDeviceName="",this._receiverDeviceModel="",this._receiverChannelTypeLabel="",this._confirmingLeave=!1,this._path="",this._onPopState=async()=>{if(window.location.pathname!==this._path||!window.location.hash)return;if(this._confirmingLeave)return;let e;this._confirmingLeave=!0;try{e=await async function(){for(const e of Xt)if(!await e.confirmLeave())return!1;return!0}()}finally{this._confirmingLeave=!1}this.isConnected&&(e?this._parseUrlHash():this._updateUrlHash())},this._onLoomNavigate=e=>{e.stopPropagation();const t=function(e){const t={kind:"unsupported",route:e},i=e.startsWith("#")?e.slice(1):e,s=i.indexOf("?"),a=s<0?i:i.slice(0,s),r=s<0?"":i.slice(s+1),n=new URLSearchParams(r);if(/^\/devices\/?$/.test(a))return{kind:"device-list"};const o=/^\/devices\/([^/]+)(?:\/channels\/(\d+))?\/?$/.exec(a);if(o){const e=Wi(o[1]);if(!e)return t;const i={kind:"device",address:e};void 0!==o[2]&&(i.channel=Number(o[2]));const s=n.get("tab");return s&&(i.sub=s),i}if(/^\/links\/new\/?$/.test(a)){const e=n.get("device")??n.get("sender")??n.get("receiver");return e?{kind:"link-wizard",address:Ui(e),query:r}:t}const l=/^\/links\/([^/]+)\/([^/]+)\/?$/.exec(a);if(l){const e=Wi(l[1]),i=Wi(l[2]);return e&&i?{kind:"link-profile",address:Ui(e),sender:e,receiver:i}:t}return t}(e.detail?.route??"");switch(t.kind){case"device-list":return void this._navigateTo("device-list");case"device":return t.address!==this._selectedDevice&&(this._selectedDeviceName=""),void this._navigateTo("loom-editor",{device:t.address,loomChannel:t.channel,loomSub:t.sub});case"link-profile":case"link-wizard":return t.address!==this._selectedDevice&&(this._selectedDeviceName=""),function(){const e=customElements.get("loom-device-editor");return!!e&&"link"in e.prototype&&"linkWizard"in e.prototype}()?void this._navigateTo("loom-editor",{device:t.address,loomChannel:void 0,loomSub:void 0,..."link-profile"===t.kind?{loomLink:{sender:t.sender,receiver:t.receiver}}:{loomWizard:t.query}}):(this._navigateTo("loom-editor",{device:t.address,loomChannel:void 0,loomSub:"links"}),void qt(this,{message:this._l("loom_editor.link_page_fallback")}));case"unsupported":return void qt(this,{message:this._l("loom_editor.unsupported_route")})}}}static{Bi=this}connectedCallback(){super.connectedCallback(),this._path=window.location.pathname,this._resolveEntryId().then(()=>{this._loadPermissions(),this._parseUrlHash()}),window.addEventListener("popstate",this._onPopState)}disconnectedCallback(){super.disconnectedCallback(),window.removeEventListener("popstate",this._onPopState)}_parseUrlHash(){const e=window.location.hash.slice(1);if(!e)return;const t=new URLSearchParams(e),i=t.get("tab"),s=t.get("view"),a=t.get("entry")||this._entryId,r=t.get("device")||"",n=t.get("interface")||"",o=t.get("channel")||"",l=t.get("channel_type")||"",d=t.get("paramset")||"MASTER",c=t.get("sender")||"",h=t.get("receiver")||"",_=t.get("sub")||void 0,p=t.get("wizard")??void 0,u=!a||this._entries.some(e=>e.entry_id===a);if(a&&u&&(this._entryId=a),i&&(this._tab=i),u)if(s&&this._isLoomEntry()&&Vi.has(s))r?this._navigateTo("loom-editor",{device:r,loomChannel:void 0,loomSub:void 0}):this._navigateTo("device-list",{});else if("loom-editor"!==s)s?this._navigateTo(s,{device:r,interfaceId:n,channel:o,channelType:l,paramsetKey:d,senderAddress:c,receiverAddress:h}):i&&this._switchTab(i);else if(this._isLoomEntry()&&r){const e=Number.parseInt(o,10);this._navigateTo("loom-editor",{device:r,loomChannel:Number.isNaN(e)?void 0:e,loomSub:_,loomLink:c&&h?{sender:c,receiver:h}:void 0,loomWizard:p})}else this._navigateTo(r?"device-detail":"device-list",{device:r,interfaceId:n});else this._navigateTo("device-list",{})}_updateUrlHash(){const e=new URLSearchParams;e.set("tab",this._tab),e.set("view",this._view),this._entryId&&e.set("entry",this._entryId),"device-list"!==this._view&&(this._selectedDevice&&e.set("device",this._selectedDevice),this._selectedInterfaceId&&e.set("interface",this._selectedInterfaceId)),"channel-config"===this._view&&(this._selectedChannel&&e.set("channel",this._selectedChannel),this._selectedChannelType&&e.set("channel_type",this._selectedChannelType),"MASTER"!==this._selectedParamsetKey&&e.set("paramset",this._selectedParamsetKey)),"link-config"===this._view&&(this._selectedSenderAddress&&e.set("sender",this._selectedSenderAddress),this._selectedReceiverAddress&&e.set("receiver",this._selectedReceiverAddress)),"add-link"===this._view&&this._selectedChannel&&e.set("channel",this._selectedChannel),"loom-editor"===this._view&&(void 0!==this._loomChannel&&e.set("channel",String(this._loomChannel)),this._loomSub&&e.set("sub",this._loomSub),this._loomLink&&(e.set("sender",this._loomLink.sender),e.set("receiver",this._loomLink.receiver)),void 0!==this._loomWizard&&e.set("wizard",this._loomWizard));const t=e.toString();window.history.pushState(null,"",`#${t}`)}static{this._STORAGE_KEY="hmip_selected_entry_id"}async _resolveEntryId(){const e=(await this.hass.callWS({type:"config_entries/get",domain:"homematicip_local"})).filter(e=>"loaded"===e.state).map(e=>({entry_id:e.entry_id,title:e.title}));if(this._entries=(await Promise.all(e.map(async e=>{let t;try{t=await Fe(this.hass,e.entry_id)}catch{return this._classifyWithoutPermissions(e)}return t.backend!==Ce?{...e,backend:t.backend}:await this._offersLoomEditor(e.entry_id,t.is_admin)?{...e,backend:Ce}:null}))).filter(e=>null!==e),1===this._entries.length)this._entryId=this._entries[0].entry_id;else if(this._entries.length>1){const e=localStorage.getItem(Bi._STORAGE_KEY);e&&this._entries.some(t=>t.entry_id===e)&&(this._entryId=e)}}async _offersLoomEditor(e,t){if(!t)return!1;try{return(await Oe(this.hass,e)).available}catch{return!0}}async _classifyWithoutPermissions(e){let t;try{t=await Oe(this.hass,e.entry_id)}catch(t){return function(e){const t=e?.code;return"string"==typeof t&&Fi.has(t)}(t)?{...e,backend:Ce}:e}return t.available?{...e,backend:Ce}:null}_isLoomEntry(){return this._entries.find(e=>e.entry_id===this._entryId)?.backend===Ce}async _loadPermissions(){const e=this._entryId;if(e)try{const t=await Fe(this.hass,e);if(e!==this._entryId)return;this._permissions=t,"firmware-files"!==this._view||t.firmware_files||this._switchTab("devices")}catch{if(e!==this._entryId)return;this._permissions={is_admin:!0,permissions:[],backend:null}}}_hasPermission(e){return!!this._permissions&&(this._permissions.is_admin||this._permissions.permissions.includes(e))}async _ensureView(e){switch(e){case"ccu-dashboard":await Promise.resolve().then(function(){return Gi});break;case"firmware-files":await Promise.resolve().then(function(){return Qi});break;case"integration-dashboard":await Promise.resolve().then(function(){return es});break;case"feature-overview":await Promise.resolve().then(function(){return ns});break;case"change-history":await Promise.resolve().then(function(){return ls})}}_navigateTo(e,t){this._ensureView(e),this._view=e,void 0!==t?.device&&(this._selectedDevice=t.device),void 0!==t?.interfaceId&&(this._selectedInterfaceId=t.interfaceId),void 0!==t?.channel&&(this._selectedChannel=t.channel),void 0!==t?.channelType&&(this._selectedChannelType=t.channelType),void 0!==t?.paramsetKey&&(this._selectedParamsetKey=t.paramsetKey),void 0!==t?.deviceName&&(this._selectedDeviceName=t.deviceName),void 0!==t?.senderAddress&&(this._selectedSenderAddress=t.senderAddress),void 0!==t?.receiverAddress&&(this._selectedReceiverAddress=t.receiverAddress),void 0!==t?.senderDeviceName&&(this._senderDeviceName=t.senderDeviceName),void 0!==t?.senderDeviceModel&&(this._senderDeviceModel=t.senderDeviceModel),void 0!==t?.senderChannelTypeLabel&&(this._senderChannelTypeLabel=t.senderChannelTypeLabel),void 0!==t?.receiverDeviceName&&(this._receiverDeviceName=t.receiverDeviceName),void 0!==t?.receiverDeviceModel&&(this._receiverDeviceModel=t.receiverDeviceModel),void 0!==t?.receiverChannelTypeLabel&&(this._receiverChannelTypeLabel=t.receiverChannelTypeLabel),t&&"loomChannel"in t&&(this._loomChannel=t.loomChannel),t&&"loomSub"in t&&(this._loomSub=t.loomSub),this._loomLink="loom-editor"===e?t?.loomLink:void 0,this._loomWizard="loom-editor"===e?t?.loomWizard:void 0,this._updateUrlHash()}_switchTab(e){switch(this._tab=e,e){case"devices":this._view="device-list";break;case"integration":this._view="integration-dashboard";break;case"ccu":this._view="ccu-dashboard";break;case"firmware":this._view="firmware-files"}this._ensureView(this._view),this._updateUrlHash()}_l(e,t){return Bt(this.hass,e,t)}_renderTabs(){const e=[{id:"devices",label:this._l("tabs.devices")}];return this._hasPermission("system_admin")&&(e.push({id:"integration",label:this._l("tabs.integration")}),Oi.includes(this._permissions?.backend??"")&&e.push({id:"ccu",label:this._l("tabs.ccu")}),this._permissions?.firmware_files&&e.push({id:"firmware",label:this._l("tabs.firmware")})),O`
      <div class="tab-bar">
        <div class="tabs">
          ${e.map(e=>O`
              <button
                class="tab ${this._tab===e.id?"active":""}"
                @click=${()=>this._switchTab(e.id)}
              >
                ${e.label}
              </button>
            `)}
        </div>
      </div>
    `}_getBreadcrumbItems(){const e=[],t=this._l("tabs.devices");if("feature-overview"===this._view)return[{label:this._l("tabs.integration"),view:"integration-dashboard"},{label:this._l("feature_overview.title")}];if("device-list"===this._view||"devices"!==this._tab)return e;if("loom-editor"===this._view)return e;e.push({label:t,view:"device-list"});const i=this._selectedDeviceName||this._selectedDevice||"...";if("device-detail"===this._view)return e.push({label:i}),e;switch(e.push({label:i,view:"device-detail",detail:{device:this._selectedDevice,interfaceId:this._selectedInterfaceId}}),this._view){case"channel-config":e.push({label:this._selectedChannel||"..."});break;case"change-history":e.push({label:this._l("change_history.title")});break;case"device-links":e.push({label:this._l("device_links.title")});break;case"link-config":e.push({label:this._l("device_links.title"),view:"device-links",detail:{device:this._selectedDevice,interfaceId:this._selectedInterfaceId}}),e.push({label:this._l("link_config.title")});break;case"add-link":e.push({label:this._l("device_links.title"),view:"device-links",detail:{device:this._selectedDevice,interfaceId:this._selectedInterfaceId}}),e.push({label:this._l("add_link.title")});break;case"device-schedule":e.push({label:this._l("device_schedule.title")})}return e}_handleBreadcrumbNavigate(e){const{view:t,...i}=e.detail;t&&this._navigateTo(t,i)}_renderBreadcrumb(){const e=this._getBreadcrumbItems();return 0===e.length?j:O`
      <hm-breadcrumb
        .items=${e}
        @breadcrumb-navigate=${this._handleBreadcrumbNavigate}
      ></hm-breadcrumb>
    `}_renderToolbar(){return O`
      <div class="toolbar">
        <ha-menu-button .hass=${this.hass} .narrow=${this.narrow}></ha-menu-button>
        <div class="main-title">${this._l("device_list.title")}</div>
      </div>
    `}_renderEntrySelector(){return this._entries.length<=1?j:O`
      <div class="entry-selector">
        <ha-select
          .label=${this._l("device_list.select_ccu")}
          .value=${this._entryId}
          .options=${this._entries.map(e=>({value:e.entry_id,label:e.title}))}
          @selected=${e=>{e.stopPropagation();const t=e.detail.value;t&&t!==this._entryId&&(this._entryId=t,localStorage.setItem(Bi._STORAGE_KEY,t),this._loadPermissions(),this._updateUrlHash())}}
          @closed=${e=>e.stopPropagation()}
        ></ha-select>
      </div>
    `}render(){if("integration-dashboard"===this._view)return O`
        ${this._renderToolbar()} ${this._renderEntrySelector()} ${this._renderTabs()}
        ${$e(this._view,O`<div class="view-content">
            <hm-integration-dashboard
              .hass=${this.hass}
              .entryId=${this._entryId}
              @show-feature-overview=${()=>this._navigateTo("feature-overview")}
            ></hm-integration-dashboard>
          </div>`)}
      `;if("feature-overview"===this._view)return O`
        ${this._renderToolbar()} ${this._renderEntrySelector()} ${this._renderTabs()}
        ${this._renderBreadcrumb()}
        ${$e(this._view,O`<div class="view-content">
            <hm-feature-overview .hass=${this.hass} .entryId=${this._entryId}></hm-feature-overview>
          </div>`)}
      `;if("ccu-dashboard"===this._view)return O`
        ${this._renderToolbar()} ${this._renderEntrySelector()} ${this._renderTabs()}
        ${$e(this._view,O`<div class="view-content">
            <hm-ccu-dashboard .hass=${this.hass} .entryId=${this._entryId}></hm-ccu-dashboard>
          </div>`)}
      `;if("firmware-files"===this._view)return O`
        ${this._renderToolbar()} ${this._renderEntrySelector()} ${this._renderTabs()}
        ${$e(this._view,O`<div class="view-content">
            <hm-firmware-files .hass=${this.hass} .entryId=${this._entryId}></hm-firmware-files>
          </div>`)}
      `;switch(this._view){case"device-list":return O`
          ${this._renderToolbar()} ${this._renderEntrySelector()} ${this._renderTabs()}
          ${$e(this._view,O`<div class="view-content">
              <hm-device-list
                .hass=${this.hass}
                .entryId=${this._entryId}
                @device-selected=${e=>this._isLoomEntry()?this._navigateTo("loom-editor",{device:e.detail.device,interfaceId:e.detail.interfaceId,deviceName:"",loomChannel:void 0,loomSub:void 0}):this._navigateTo("device-detail",e.detail)}
              ></hm-device-list>
            </div>`)}
        `;case"loom-editor":return O`
          ${this._renderToolbar()} ${this._renderBreadcrumb()}
          ${$e(this._view,O`<div class="view-content">
              <hm-loom-device-editor
                .hass=${this.hass}
                .entryId=${this._entryId}
                .address=${this._selectedDevice}
                .channel=${this._loomChannel}
                .sub=${this._loomSub}
                .link=${this._loomLink}
                .linkWizard=${this._loomWizard}
                @loom-navigate=${this._onLoomNavigate}
              ></hm-loom-device-editor>
            </div>`)}
        `;case"device-detail":return O`
          ${this._renderToolbar()} ${this._renderBreadcrumb()}
          ${$e(this._view,O`<div class="view-content">
              <hm-device-detail
                .hass=${this.hass}
                .entryId=${this._entryId}
                .interfaceId=${this._selectedInterfaceId}
                .deviceAddress=${this._selectedDevice}
                .editable=${this._hasPermission("device_config")}
                @channel-selected=${e=>this._navigateTo("channel-config",e.detail)}
                @show-history=${e=>this._navigateTo("change-history",e.detail)}
                @show-links=${e=>this._navigateTo("device-links",e.detail)}
                @show-schedules=${e=>this._navigateTo("device-schedule",e.detail)}
                @back=${()=>this._navigateTo("device-list")}
              ></hm-device-detail>
            </div>`)}
        `;case"channel-config":return O`
          ${this._renderToolbar()} ${this._renderBreadcrumb()}
          ${$e(this._view,O`<div class="view-content">
              <hm-channel-config
                .hass=${this.hass}
                .entryId=${this._entryId}
                .interfaceId=${this._selectedInterfaceId}
                .channelAddress=${this._selectedChannel}
                .channelType=${this._selectedChannelType}
                .paramsetKey=${this._selectedParamsetKey}
                .deviceName=${this._selectedDeviceName}
                .editable=${this._hasPermission("device_config")}
                @back=${()=>this._navigateTo("device-detail",{device:this._selectedDevice,interfaceId:this._selectedInterfaceId})}
              ></hm-channel-config>
            </div>`)}
        `;case"change-history":return O`
          ${this._renderToolbar()} ${this._renderBreadcrumb()}
          ${$e(this._view,O`<div class="view-content">
              <hm-change-history
                .hass=${this.hass}
                .entryId=${this._entryId}
                .filterDevice=${this._selectedDevice}
                .editable=${this._hasPermission("system_admin")}
                @back=${()=>this._navigateTo(this._selectedDevice?"device-detail":"device-list",this._selectedDevice?{device:this._selectedDevice,interfaceId:this._selectedInterfaceId}:void 0)}
              ></hm-change-history>
            </div>`)}
        `;case"device-links":return O`
          ${this._renderToolbar()} ${this._renderBreadcrumb()}
          ${$e(this._view,O`<div class="view-content">
              <hm-device-links
                .hass=${this.hass}
                .entryId=${this._entryId}
                .interfaceId=${this._selectedInterfaceId}
                .deviceAddress=${this._selectedDevice}
                .deviceName=${this._selectedDeviceName}
                .editable=${this._hasPermission("device_links")}
                @configure-link=${e=>this._navigateTo("link-config",e.detail)}
                @add-link=${e=>this._navigateTo("add-link",e.detail)}
                @back=${()=>this._navigateTo("device-detail",{device:this._selectedDevice,interfaceId:this._selectedInterfaceId})}
              ></hm-device-links>
            </div>`)}
        `;case"link-config":return O`
          ${this._renderToolbar()} ${this._renderBreadcrumb()}
          ${$e(this._view,O`<div class="view-content">
              <hm-link-config
                .hass=${this.hass}
                .entryId=${this._entryId}
                .interfaceId=${this._selectedInterfaceId}
                .senderAddress=${this._selectedSenderAddress}
                .receiverAddress=${this._selectedReceiverAddress}
                .editable=${this._hasPermission("device_links")}
                .senderDeviceName=${this._senderDeviceName}
                .senderDeviceModel=${this._senderDeviceModel}
                .senderChannelTypeLabel=${this._senderChannelTypeLabel}
                .receiverDeviceName=${this._receiverDeviceName}
                .receiverDeviceModel=${this._receiverDeviceModel}
                .receiverChannelTypeLabel=${this._receiverChannelTypeLabel}
                @back=${()=>this._navigateTo("device-links",{device:this._selectedDevice,interfaceId:this._selectedInterfaceId})}
              ></hm-link-config>
            </div>`)}
        `;case"add-link":return O`
          ${this._renderToolbar()} ${this._renderBreadcrumb()}
          ${$e(this._view,O`<div class="view-content">
              <hm-add-link
                .hass=${this.hass}
                .entryId=${this._entryId}
                .interfaceId=${this._selectedInterfaceId}
                .deviceAddress=${this._selectedDevice}
                @link-created=${()=>this._navigateTo("device-links",{device:this._selectedDevice,interfaceId:this._selectedInterfaceId})}
                @back=${()=>this._navigateTo("device-links",{device:this._selectedDevice,interfaceId:this._selectedInterfaceId})}
              ></hm-add-link>
            </div>`)}
        `;case"device-schedule":return O`
          ${this._renderToolbar()} ${this._renderBreadcrumb()}
          ${$e(this._view,O`<div class="view-content">
              <hm-device-schedule
                .hass=${this.hass}
                .entryId=${this._entryId}
                .deviceAddress=${this._selectedDevice}
                .deviceName=${this._selectedDeviceName}
                .editable=${this._hasPermission("schedule_edit")}
                @back=${()=>this._navigateTo(this._selectedDevice?"device-detail":"device-list",this._selectedDevice?{device:this._selectedDevice,interfaceId:this._selectedInterfaceId}:void 0)}
              ></hm-device-schedule>
            </div>`)}
        `}}static{this.styles=n`
    :host {
      display: block;
      font-family: var(--paper-font-body1_-_font-family, "Roboto", sans-serif);
      color: var(--primary-text-color);
    }

    /* The toolbar and the tab bar span the full width; everything else — including the
       tabs inside the bar — shares one centered column. */
    .entry-selector,
    .tabs,
    hm-breadcrumb,
    .view-content {
      max-width: 1200px;
      margin-inline: auto;
      padding-inline: 16px;
      box-sizing: border-box;
    }

    .toolbar {
      display: flex;
      height: var(--header-height, 56px);
      align-items: center;
      background-color: var(--app-header-background-color, var(--primary-color));
      color: var(--app-header-text-color, var(--text-primary-color, #fff));
      font-size: 20px;
      --ha-icon-button-color: var(--app-header-text-color, var(--text-primary-color, #fff));
      border-bottom: var(--app-header-border-bottom);
      box-sizing: border-box;
    }

    .main-title {
      font-weight: 400;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      padding-inline-start: var(--ha-space-6, 24px);
    }

    hm-breadcrumb {
      display: block;
    }

    .entry-selector {
      padding-block: 16px 0;
    }

    .entry-selector ha-select {
      width: 100%;
    }

    /* Carries the header's surface across the full width, so the bar reads as part of it. */
    .tab-bar {
      background-color: var(--app-header-background-color, var(--primary-color));
      border-bottom: 2px solid var(--divider-color);
    }

    .tabs {
      display: flex;
      gap: 4px;
      padding-block: 16px 0;
    }

    .tab {
      padding: 8px 16px;
      border: none;
      background: none;
      font-size: 14px;
      font-weight: 500;
      color: var(--secondary-text-color);
      cursor: pointer;
      border-bottom: 2px solid transparent;
      margin-bottom: -2px;
      transition:
        color 0.2s,
        border-color 0.2s;
      font-family: inherit;
    }

    .tab:hover {
      color: var(--primary-text-color);
    }

    .tab.active {
      color: var(--primary-color);
      border-bottom-color: var(--primary-color);
    }

    @keyframes fadeIn {
      from {
        opacity: 0;
        transform: translateY(4px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }

    .view-content {
      animation: fadeIn 0.2s ease-out;
      padding-block: 16px;
    }

    @media (max-width: 600px) {
      .entry-selector,
      .tabs,
      hm-breadcrumb,
      .view-content {
        padding-inline: 8px;
      }

      .entry-selector {
        padding-block: 8px 0;
      }

      .tabs {
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
        scrollbar-width: none;
        padding-block: 8px 0;
      }

      .tabs::-webkit-scrollbar {
        display: none;
      }

      .tab {
        padding: 8px 12px;
        font-size: 13px;
        white-space: nowrap;
      }

      .view-content {
        padding-block: 8px;
      }
    }
  `}};var ji;e([he({attribute:!1})],Hi.prototype,"hass",void 0),e([he({attribute:!1})],Hi.prototype,"panel",void 0),e([he({type:Boolean,reflect:!0})],Hi.prototype,"narrow",void 0),e([_e()],Hi.prototype,"_tab",void 0),e([_e()],Hi.prototype,"_view",void 0),e([_e()],Hi.prototype,"_entryId",void 0),e([_e()],Hi.prototype,"_entries",void 0),e([_e()],Hi.prototype,"_selectedDevice",void 0),e([_e()],Hi.prototype,"_selectedInterfaceId",void 0),e([_e()],Hi.prototype,"_selectedChannel",void 0),e([_e()],Hi.prototype,"_selectedChannelType",void 0),e([_e()],Hi.prototype,"_selectedParamsetKey",void 0),e([_e()],Hi.prototype,"_selectedDeviceName",void 0),e([_e()],Hi.prototype,"_selectedSenderAddress",void 0),e([_e()],Hi.prototype,"_selectedReceiverAddress",void 0),e([_e()],Hi.prototype,"_permissions",void 0),e([_e()],Hi.prototype,"_senderDeviceName",void 0),e([_e()],Hi.prototype,"_senderDeviceModel",void 0),e([_e()],Hi.prototype,"_senderChannelTypeLabel",void 0),e([_e()],Hi.prototype,"_receiverDeviceName",void 0),e([_e()],Hi.prototype,"_receiverDeviceModel",void 0),e([_e()],Hi.prototype,"_receiverChannelTypeLabel",void 0),e([_e()],Hi.prototype,"_loomChannel",void 0),e([_e()],Hi.prototype,"_loomSub",void 0),e([_e()],Hi.prototype,"_loomLink",void 0),e([_e()],Hi.prototype,"_loomWizard",void 0),Hi=Bi=e([we("homematic-config")],Hi);let Ki=class extends oe{constructor(){super(...arguments),this.entryId="",this._subTab="general",this._sysInfo=null,this._installMode=null,this._signalDevices=null,this._firmware=null,this._inboxDevices=[],this._serviceMessages=[],this._alarmMessages=[],this._loading=!0,this._error="",this._backupRunning=!1,this._refreshingFirmware=!1,this._signalSortColumn="name",this._signalSortAsc=!0,this._signalFilter="",this._signalInterfaceFilter="",this._signalReachableFilter="",this._signalBatteryFilter="",this._firmwareSortColumn="name",this._firmwareSortAsc=!0,this._firmwareFilter="",this._firmwareStateFilter=""}static{ji=this}static{this._POLL_INTERVAL=3e4}disconnectedCallback(){super.disconnectedCallback(),this._stopInstallModePolling(),this._stopPolling()}willUpdate(e){e.has("entryId")&&(this._stopPolling(),this._stopInstallModePolling(),this._sysInfo=null,this._installMode=null,this._signalDevices=null,this._firmware=null,this._inboxDevices=[],this._serviceMessages=[],this._alarmMessages=[],this._error="",this._loading=!0,this._backupRunning=!1,this._refreshingFirmware=!1)}_shows(e){return this.isConnected&&e===this.entryId}updated(e){e.has("entryId")&&this.entryId&&this._fetchAll()}_scheduleNextPoll(){this._stopPolling(),this._pollTimer=setTimeout(()=>this._fetchAll(),ji._POLL_INTERVAL)}_stopPolling(){void 0!==this._pollTimer&&(clearTimeout(this._pollTimer),this._pollTimer=void 0)}async _fetchAll(){const e=this.entryId;if(e){null===this._sysInfo&&(this._loading=!0),this._error="";try{const[t,i,s,a,r,n,o]=await Promise.all([Ye(this.hass,e),Ze(this.hass,e),qe(this.hass,e),Qe(this.hass,e),Xe(this.hass,e).catch(()=>[]),Je(this.hass,e).catch(()=>[]),et(this.hass,e).catch(()=>[])]);if(!this._shows(e))return;this._sysInfo=t,this._installMode=i,this._signalDevices=s,this._firmware=a,this._inboxDevices=r,this._serviceMessages=n,this._alarmMessages=o,(i.hmip.active||i.bidcos.active)&&this._startInstallModePolling()}catch(t){this._shows(e)&&(this._error=Ee(t))}finally{this._shows(e)&&(this._loading=!1,this._scheduleNextPoll())}}}_l(e,t){return Bt(this.hass,e,t)}async _handleCreateBackup(){const{entryId:e}=this;if(await Zt(0,{title:this._l("ccu.create_backup_title"),text:this._l("ccu.create_backup_text"),confirmText:this._l("ccu.create_backup"),dismissText:this._l("common.cancel")})){this._backupRunning=!0;try{const t=await async function(e,t){return e.callWS({type:"homematicip_local/ccu/create_backup",entry_id:t})}(this.hass,e);if(t.success){const e=(t.size/1024/1024).toFixed(1);qt(this,{message:this._l("ccu.backup_success",{filename:t.filename,size:e})})}}catch{qt(this,{message:this._l("ccu.backup_failed")})}finally{this._shows(e)&&(this._backupRunning=!1)}}}async _handleTriggerInstallMode(e){const{entryId:t}=this,i="hmip"===e?"HmIP-RF":"BidCos-RF";if(await Zt(0,{title:this._l("ccu.install_mode_title"),text:this._l("ccu.install_mode_text",{interface:i}),confirmText:this._l("ccu.activate"),dismissText:this._l("common.cancel")}))try{await async function(e,t,i){return e.callWS({type:"homematicip_local/ccu/trigger_install_mode",entry_id:t,interface:i})}(this.hass,t,e),qt(this,{message:this._l("ccu.install_mode_activated",{interface:i})});const s=await Ze(this.hass,t);if(!this._shows(t))return;this._installMode=s,this._startInstallModePolling()}catch{qt(this,{message:this._l("ccu.action_failed")})}}_startInstallModePolling(){this._stopInstallModePolling();const{entryId:e}=this,t=setTimeout(async()=>{try{const i=await Ze(this.hass,e);if(this._installModeTimer!==t)return;this._installMode=i,i.hmip.active||i.bidcos.active?this._startInstallModePolling():this._stopInstallModePolling()}catch{this._installModeTimer===t&&this._stopInstallModePolling()}},1e3);this._installModeTimer=t}_stopInstallModePolling(){void 0!==this._installModeTimer&&(clearTimeout(this._installModeTimer),this._installModeTimer=void 0)}async _handleRefreshFirmware(){const{entryId:e}=this;this._refreshingFirmware=!0;try{await async function(e,t){return e.callWS({type:"homematicip_local/ccu/refresh_firmware_data",entry_id:t})}(this.hass,e),qt(this,{message:this._l("ccu.firmware_refreshed")});const t=await Qe(this.hass,e);if(!this._shows(e))return;this._firmware=t}catch{qt(this,{message:this._l("ccu.action_failed")})}finally{this._shows(e)&&(this._refreshingFirmware=!1)}}async _handleUpdateFirmware(e){const{entryId:t}=this;if(await Zt(0,{title:this._l("ccu.update_firmware"),text:this._l("ccu.update_firmware_confirm",{device:e.name}),confirmText:this._l("ccu.update_firmware"),dismissText:this._l("common.cancel")}))try{await async function(e,t,i){return e.callWS({type:"homematicip_local/ccu/update_firmware",entry_id:t,device_address:i})}(this.hass,t,e.address),qt(this,{message:this._l("ccu.update_firmware_success",{device:e.name})})}catch{qt(this,{message:this._l("ccu.update_firmware_failed")})}}_switchSubTab(e){this._subTab=e}_renderSubTabs(){const e=[{id:"general",label:this._l("ccu.tab_general")},{id:"messages",label:this._l("ccu.tab_messages"),badge:this._serviceMessages.length+this._alarmMessages.length},{id:"pairing",label:this._l("ccu.tab_pairing"),badge:this._inboxDevices.length},{id:"signal",label:this._l("ccu.tab_signal")},{id:"firmware",label:this._l("ccu.tab_firmware")}];return O`
      <div class="sub-tab-bar">
        ${e.map(e=>O`
            <button
              class="sub-tab ${this._subTab===e.id?"active":""}"
              @click=${()=>this._switchSubTab(e.id)}
            >
              ${e.label} ${e.badge?O`<span class="tab-badge">${e.badge}</span>`:j}
            </button>
          `)}
      </div>
    `}_renderSubTabContent(){switch(this._subTab){case"general":return O`${this._renderSystemInfoCard()} ${this._renderActionsCard()}`;case"pairing":return O`${this._renderInstallModeCard()} ${this._renderInboxCard()}`;case"messages":return O`${this._renderServiceMessagesCard()} ${this._renderAlarmMessagesCard()}`;case"signal":return O`${this._renderSignalQualityCard()}`;case"firmware":return O`${this._renderFirmwareCard()}`}}render(){return this.entryId?this._loading?O`<div class="loading">${this._l("common.loading")}</div>`:this._error?O`<div class="error">${this._error}</div>`:O` ${this._renderSubTabs()} ${this._renderSubTabContent()} `:O`<div class="empty-state">${this._l("device_list.no_entry_selected")}</div>`}_renderSystemInfoCard(){if(!this._sysInfo)return j;const e=this._sysInfo;return O`
      <ha-card>
        <div class="card-header">${this._l("ccu.system_information")}</div>
        <div class="card-content">
          <div class="kv-grid">
            <div class="kv-item">
              <span class="kv-label">${this._l("ccu.name")}</span>
              <span class="kv-value">${e.name}</span>
            </div>
            ${e.model?O`
                    <div class="kv-item">
                      <span class="kv-label">${this._l("ccu.model")}</span>
                      <span class="kv-value">${e.model}</span>
                    </div>
                  `:j}
            ${e.version?O`
                    <div class="kv-item">
                      <span class="kv-label">${this._l("ccu.version")}</span>
                      <span class="kv-value">${e.version}</span>
                    </div>
                  `:j}
            ${e.serial?O`
                    <div class="kv-item">
                      <span class="kv-label">${this._l("ccu.serial")}</span>
                      <span class="kv-value">${e.serial}</span>
                    </div>
                  `:j}
            <div class="kv-item">
              <span class="kv-label">${this._l("ccu.hostname")}</span>
              <span class="kv-value">${e.hostname}</span>
            </div>
            ${e.ccu_type?O`
                    <div class="kv-item">
                      <span class="kv-label">${this._l("ccu.ccu_type")}</span>
                      <span class="kv-value">${e.ccu_type}</span>
                    </div>
                  `:j}
            <div class="kv-item">
              <span class="kv-label">${this._l("ccu.interfaces")}</span>
              <span class="kv-value">${e.available_interfaces.join(", ")}</span>
            </div>
            ${null!==e.auth_enabled?O`
                    <div class="kv-item">
                      <span class="kv-label">${this._l("ccu.auth_enabled")}</span>
                      <span class="kv-value"
                        >${this._l(e.auth_enabled?"common.yes":"common.no")}</span
                      >
                    </div>
                  `:j}
          </div>
          <div class="status-badges"></div>
        </div>
      </ha-card>
    `}_renderInstallModeCard(){if(!this._installMode)return j;const{hmip:e,bidcos:t}=this._installMode;return e.available||t.available?O`
      <ha-card>
        <div class="card-header">${this._l("ccu.install_mode")}</div>
        <div class="card-content">
          <div class="install-mode-grid">
            ${e.available?this._renderInstallModeItem("HmIP-RF","hmip",e):j}
            ${t.available?this._renderInstallModeItem("BidCos-RF","bidcos",t):j}
          </div>
        </div>
      </ha-card>
    `:j}_renderInstallModeItem(e,t,i){return O`
      <div class="install-mode-item">
        <div class="install-mode-header">
          <span class="install-mode-label">${e}</span>
          <span class="install-mode-status ${i.active?"active":""}">
            ${this._l(i.active?"ccu.active":"ccu.inactive")}
          </span>
        </div>
        ${i.active&&null!==i.remaining_seconds?O`<span class="install-mode-remaining"
                >${this._l("ccu.remaining_seconds",{seconds:i.remaining_seconds})}</span
              >`:j}
        ${i.active?j:O`
                <ha-button @click=${()=>this._handleTriggerInstallMode(t)}>
                  ${this._l("ccu.activate")}
                </ha-button>
              `}
      </div>
    `}async _handleAcceptInboxDevice(e){const{entryId:t}=this,i=await(s={title:this._l("ccu.accept_device_title"),text:this._l("ccu.accept_device_text",{device:e.name||e.address}),inputLabel:this._l("ccu.device_name"),defaultValue:e.name||"",confirmText:this._l("ccu.accept"),dismissText:this._l("common.cancel")},new Promise(e=>{const t=[];s.inputLabel&&t.push(Gt("label","display: block; margin-bottom: 4px; font-size: 12px; color: var(--secondary-text-color, #727272);",s.inputLabel));const i=Gt("input",Kt);i.type="text",i.className="prompt-input",i.value=s.defaultValue??"",t.push(i);const{close:a}=Yt(s,t,t=>e(t?i.value:null));i.addEventListener("keydown",e=>{"Enter"===e.key&&a(!0)}),i.focus(),i.select()}));var s;if(null!==i)try{await async function(e,t,i,s,a){return e.callWS({type:"homematicip_local/ccu/accept_inbox_device",entry_id:t,device_address:i,...s&&a?{device_name:s,device_id:a}:{}})}(this.hass,t,e.address,i||void 0,i?e.device_id:void 0),qt(this,{message:this._l("ccu.accept_device_success",{device:i||e.address})});const s=await Xe(this.hass,t).catch(()=>[]);if(!this._shows(t))return;this._inboxDevices=s}catch{qt(this,{message:this._l("ccu.action_failed")})}}async _handleAcknowledgeServiceMessage(e){const{entryId:t}=this;try{await async function(e,t,i){return e.callWS({type:"homematicip_local/ccu/acknowledge_service_message",entry_id:t,msg_id:i})}(this.hass,t,e.msg_id),qt(this,{message:this._l("ccu.message_acknowledged")});const i=await Je(this.hass,t).catch(()=>[]);if(!this._shows(t))return;this._serviceMessages=i}catch{qt(this,{message:this._l("ccu.action_failed")})}}async _handleAcknowledgeAlarmMessage(e){const{entryId:t}=this;try{await async function(e,t,i){return e.callWS({type:"homematicip_local/ccu/acknowledge_alarm_message",entry_id:t,alarm_id:i})}(this.hass,t,e.alarm_id),qt(this,{message:this._l("ccu.message_acknowledged")});const i=await et(this.hass,t).catch(()=>[]);if(!this._shows(t))return;this._alarmMessages=i}catch{qt(this,{message:this._l("ccu.action_failed")})}}_renderInboxCard(){return O`
      <ha-card>
        <div class="card-header">
          <span>${this._l("ccu.inbox")}</span>
          ${this._inboxDevices.length>0?O`<span class="badge">${this._inboxDevices.length}</span>`:j}
        </div>
        <div class="card-content">
          ${0===this._inboxDevices.length?O`<div class="empty-hint">${this._l("ccu.no_inbox_devices")}</div>`:O`
                  <div class="table-wrapper">
                    <table>
                      <thead>
                        <tr>
                          <th>${this._l("ccu.device")}</th>
                          <th>${this._l("ccu.address")}</th>
                          <th>${this._l("ccu.device_type")}</th>
                          <th>${this._l("ccu.interface")}</th>
                          <th></th>
                        </tr>
                      </thead>
                      <tbody>
                        ${this._inboxDevices.map(e=>O`
                            <tr>
                              <td class="device-name" data-label=${this._l("ccu.device")}>
                                ${e.name||"—"}
                              </td>
                              <td data-label=${this._l("ccu.address")}>${e.address}</td>
                              <td data-label=${this._l("ccu.device_type")}>${e.device_type}</td>
                              <td data-label=${this._l("ccu.interface")}>${e.interface}</td>
                              <td>
                                <ha-button @click=${()=>this._handleAcceptInboxDevice(e)}>
                                  ${this._l("ccu.accept")}
                                </ha-button>
                              </td>
                            </tr>
                          `)}
                      </tbody>
                    </table>
                  </div>
                `}
        </div>
      </ha-card>
    `}_renderServiceMessagesCard(){return O`
      <ha-card>
        <div class="card-header">
          <span>${this._l("ccu.service_messages")}</span>
          ${this._serviceMessages.length>0?O`<span class="badge warning">${this._serviceMessages.length}</span>`:j}
        </div>
        <div class="card-content">
          ${0===this._serviceMessages.length?O`<div class="empty-hint">${this._l("ccu.no_service_messages")}</div>`:O`<div class="table-wrapper">
                  <table>
                    <thead>
                      <tr>
                        <th>${this._l("ccu.device")}</th>
                        <th>${this._l("ccu.address")}</th>
                        <th>${this._l("ccu.msg_type")}</th>
                        <th>${this._l("ccu.message")}</th>
                        <th>${this._l("ccu.timestamp")}</th>
                        <th>${this._l("ccu.counter_label")}</th>
                        <th></th>
                      </tr>
                    </thead>
                    <tbody>
                      ${this._serviceMessages.map(e=>O`
                          <tr>
                            <td class="device-name" data-label=${this._l("ccu.device")}>
                              ${e.device_name||"—"}
                            </td>
                            <td data-label=${this._l("ccu.address")}>${e.address||"—"}</td>
                            <td data-label=${this._l("ccu.msg_type")}>
                              <span class="msg-type msg-type-${e.msg_type}">
                                ${e.msg_type_name}
                              </span>
                            </td>
                            <td data-label=${this._l("ccu.message")}>${e.display_name}</td>
                            <td class="timestamp-cell" data-label=${this._l("ccu.timestamp")}>
                              ${e.timestamp||"—"}
                            </td>
                            <td data-label=${this._l("ccu.counter_label")}>
                              ${e.counter>1?e.counter:""}
                            </td>
                            <td>
                              ${e.quittable?O`
                                      <ha-button
                                        @click=${()=>this._handleAcknowledgeServiceMessage(e)}
                                      >
                                        ${this._l("ccu.acknowledge")}
                                      </ha-button>
                                    `:j}
                            </td>
                          </tr>
                        `)}
                    </tbody>
                  </table>
                </div>`}
        </div>
      </ha-card>
    `}_renderAlarmMessagesCard(){return O`
      <ha-card>
        <div class="card-header">
          <span>${this._l("ccu.alarm_messages")}</span>
          ${this._alarmMessages.length>0?O`<span class="badge error">${this._alarmMessages.length}</span>`:j}
        </div>
        <div class="card-content">
          ${0===this._alarmMessages.length?O`<div class="empty-hint">${this._l("ccu.no_alarm_messages")}</div>`:O`<div class="table-wrapper">
                  <table>
                    <thead>
                      <tr>
                        <th>${this._l("ccu.device")}</th>
                        <th>${this._l("ccu.message")}</th>
                        <th>${this._l("ccu.description")}</th>
                        <th>${this._l("ccu.last_trigger")}</th>
                        <th>${this._l("ccu.timestamp")}</th>
                        <th>${this._l("ccu.counter_label")}</th>
                        <th></th>
                      </tr>
                    </thead>
                    <tbody>
                      ${this._alarmMessages.map(e=>O`
                          <tr>
                            <td class="device-name" data-label=${this._l("ccu.device")}>
                              ${e.device_name||"—"}
                            </td>
                            <td data-label=${this._l("ccu.message")}>${e.display_name}</td>
                            <td data-label=${this._l("ccu.description")}>
                              ${e.description||"—"}
                            </td>
                            <td data-label=${this._l("ccu.last_trigger")}>
                              ${e.last_trigger||"—"}
                            </td>
                            <td class="timestamp-cell" data-label=${this._l("ccu.timestamp")}>
                              ${e.timestamp||"—"}
                            </td>
                            <td data-label=${this._l("ccu.counter_label")}>
                              ${e.counter>1?e.counter:""}
                            </td>
                            <td>
                              <ha-button @click=${()=>this._handleAcknowledgeAlarmMessage(e)}>
                                ${this._l("ccu.acknowledge")}
                              </ha-button>
                            </td>
                          </tr>
                        `)}
                    </tbody>
                  </table>
                </div>`}
        </div>
      </ha-card>
    `}_filterSignalDevices(e){return e.filter(e=>{if(this._signalFilter){const t=this._signalFilter.toLowerCase();if(!e.name.toLowerCase().includes(t)&&!e.model.toLowerCase().includes(t))return!1}if(this._signalInterfaceFilter&&e.interface_id!==this._signalInterfaceFilter)return!1;if(this._signalReachableFilter&&String(e.is_reachable)!==this._signalReachableFilter)return!1;if(this._signalBatteryFilter){if("low"===this._signalBatteryFilter&&!0!==e.low_battery)return!1;if("ok"===this._signalBatteryFilter&&!1!==e.low_battery)return!1}return!0})}_renderSignalQualityCard(){if(!this._signalDevices||0===this._signalDevices.length)return j;const e=this._signalDevices.length>10,t=e?this._filterSignalDevices(this._signalDevices):this._signalDevices,i=[...t].sort((e,t)=>{const i=this._signalSortColumn,s=this._compareValues(e[i],t[i]);return this._signalSortAsc?s:-s}),s=e&&t.length!==this._signalDevices.length,a=[...new Set(this._signalDevices.map(e=>e.interface_id))].sort();return O`
      <ha-card>
        <div class="card-header">${this._l("ccu.signal_quality")}</div>
        <div class="card-content table-wrapper">
          ${e?O`
                  <div class="filter-bar">
                    <ha-input
                      .value=${this._signalFilter}
                      .placeholder=${this._l("ccu.filter_devices")}
                      aria-label=${this._l("ccu.filter_devices")}
                      @input=${e=>{this._signalFilter=e.target.value}}
                      class="filter-search"
                    ></ha-input>
                    <div class="filter-selects">
                      <ha-select
                        .label=${this._l("ccu.interface")}
                        .value=${this._signalInterfaceFilter}
                        .options=${[{value:"",label:this._l("ccu.filter_all")},...a.map(e=>({value:e,label:e}))]}
                        @selected=${e=>{e.stopPropagation(),this._signalInterfaceFilter=e.detail.value??""}}
                        @closed=${e=>e.stopPropagation()}
                      ></ha-select>
                      <ha-select
                        .label=${this._l("ccu.reachable")}
                        .value=${this._signalReachableFilter}
                        .options=${[{value:"",label:this._l("ccu.filter_all")},{value:"true",label:this._l("common.yes")},{value:"false",label:this._l("common.no")}]}
                        @selected=${e=>{e.stopPropagation(),this._signalReachableFilter=e.detail.value??""}}
                        @closed=${e=>e.stopPropagation()}
                      ></ha-select>
                      <ha-select
                        .label=${this._l("ccu.battery")}
                        .value=${this._signalBatteryFilter}
                        .options=${[{value:"",label:this._l("ccu.filter_all")},{value:"ok",label:this._l("ccu.ok")},{value:"low",label:this._l("ccu.low")}]}
                        @selected=${e=>{e.stopPropagation(),this._signalBatteryFilter=e.detail.value??""}}
                        @closed=${e=>e.stopPropagation()}
                      ></ha-select>
                    </div>
                  </div>
                  ${s?O`<div class="filter-count">
                          ${this._l("ccu.filter_result",{count:t.length,total:this._signalDevices.length})}
                        </div>`:j}
                `:j}
          <table>
            <thead>
              <tr>
                <th @click=${()=>this._toggleSignalSort("name")}>
                  ${this._l("ccu.device")} ${this._sortIcon("signal","name")}
                </th>
                <th @click=${()=>this._toggleSignalSort("model")}>
                  ${this._l("ccu.model")} ${this._sortIcon("signal","model")}
                </th>
                <th @click=${()=>this._toggleSignalSort("interface_id")}>
                  ${this._l("ccu.interface")} ${this._sortIcon("signal","interface_id")}
                </th>
                <th @click=${()=>this._toggleSignalSort("is_reachable")}>
                  ${this._l("ccu.reachable")} ${this._sortIcon("signal","is_reachable")}
                </th>
                <th @click=${()=>this._toggleSignalSort("rssi_device")}>
                  ${this._l("ccu.rssi_device")} ${this._sortIcon("signal","rssi_device")}
                </th>
                <th @click=${()=>this._toggleSignalSort("rssi_peer")}>
                  ${this._l("ccu.rssi_peer")} ${this._sortIcon("signal","rssi_peer")}
                </th>
                <th @click=${()=>this._toggleSignalSort("low_battery")}>
                  ${this._l("ccu.battery")} ${this._sortIcon("signal","low_battery")}
                </th>
              </tr>
            </thead>
            <tbody>
              ${i.map(e=>O`
                  <tr class="${e.is_reachable?"":"unreachable-row"}">
                    <td class="device-name" data-label=${this._l("ccu.device")}>${e.name}</td>
                    <td data-label=${this._l("ccu.model")}>${e.model}</td>
                    <td data-label=${this._l("ccu.interface")}>${e.interface_id}</td>
                    <td data-label=${this._l("ccu.reachable")}>
                      <span class="status-dot ${e.is_reachable?"online":"offline"}"></span>
                    </td>
                    <td data-label=${this._l("ccu.rssi_device")}>${e.rssi_device??"—"}</td>
                    <td data-label=${this._l("ccu.rssi_peer")}>${e.rssi_peer??"—"}</td>
                    <td data-label=${this._l("ccu.battery")}>
                      ${null===e.low_battery?"—":e.low_battery?O`<span class="warn-text">${this._l("ccu.low")}</span>`:this._l("ccu.ok")}
                    </td>
                  </tr>
                `)}
            </tbody>
          </table>
        </div>
      </ha-card>
    `}_filterFirmwareDevices(e){return e.filter(e=>{if(this._firmwareFilter){const t=this._firmwareFilter.toLowerCase();if(!e.name.toLowerCase().includes(t)&&!e.model.toLowerCase().includes(t))return!1}return!this._firmwareStateFilter||e.firmware_update_state===this._firmwareStateFilter})}_renderFirmwareCard(){if(!this._firmware)return j;const e=this._firmware.devices,t=e.length>10,i=t?this._filterFirmwareDevices(e):e,s=[...i].sort((e,t)=>{const i=this._firmwareSortColumn,s=this._compareValues(e[i],t[i]);return this._firmwareSortAsc?s:-s}),a=t&&i.length!==e.length,r=[...new Set(e.map(e=>e.firmware_update_state))].sort();return O`
      <ha-card>
        <div class="card-header">
          <span>${this._l("ccu.firmware_overview")}</span>
          ${this._firmware.summary.firmware_updatable>0?O`<span class="badge"
                  >${this._firmware.summary.firmware_updatable} ${this._l("ccu.updatable")}</span
                >`:j}
        </div>
        <div class="card-content table-wrapper">
          <div class="action-bar">
            <ha-button @click=${this._handleRefreshFirmware} .disabled=${this._refreshingFirmware}>
              ${this._l(this._refreshingFirmware?"common.loading":"ccu.refresh_firmware")}
            </ha-button>
          </div>
          ${t?O`
                  <div class="filter-bar">
                    <ha-input
                      .value=${this._firmwareFilter}
                      .placeholder=${this._l("ccu.filter_devices")}
                      aria-label=${this._l("ccu.filter_devices")}
                      @input=${e=>{this._firmwareFilter=e.target.value}}
                      class="filter-search"
                    ></ha-input>
                    <div class="filter-selects">
                      <ha-select
                        .label=${this._l("ccu.state")}
                        .value=${this._firmwareStateFilter}
                        .options=${[{value:"",label:this._l("ccu.filter_all")},...r.map(e=>({value:e,label:e}))]}
                        @selected=${e=>{e.stopPropagation(),this._firmwareStateFilter=e.detail.value??""}}
                        @closed=${e=>e.stopPropagation()}
                      ></ha-select>
                    </div>
                  </div>
                  ${a?O`<div class="filter-count">
                          ${this._l("ccu.filter_result",{count:i.length,total:e.length})}
                        </div>`:j}
                `:j}
          <table>
            <thead>
              <tr>
                <th @click=${()=>this._toggleFirmwareSort("name")}>
                  ${this._l("ccu.device")} ${this._sortIcon("firmware","name")}
                </th>
                <th @click=${()=>this._toggleFirmwareSort("model")}>
                  ${this._l("ccu.model")} ${this._sortIcon("firmware","model")}
                </th>
                <th @click=${()=>this._toggleFirmwareSort("firmware")}>
                  ${this._l("ccu.current_fw")} ${this._sortIcon("firmware","firmware")}
                </th>
                <th @click=${()=>this._toggleFirmwareSort("available_firmware")}>
                  ${this._l("ccu.available_fw")} ${this._sortIcon("firmware","available_firmware")}
                </th>
                <th @click=${()=>this._toggleFirmwareSort("firmware_update_state")}>
                  ${this._l("ccu.state")} ${this._sortIcon("firmware","firmware_update_state")}
                </th>
              </tr>
            </thead>
            <tbody>
              ${s.map(e=>O`
                  <tr class="${e.firmware_updatable?"updatable-row":""}">
                    <td class="device-name" data-label=${this._l("ccu.device")}>${e.name}</td>
                    <td data-label=${this._l("ccu.model")}>${e.model}</td>
                    <td data-label=${this._l("ccu.current_fw")}>${e.firmware}</td>
                    <td data-label=${this._l("ccu.available_fw")}>
                      ${e.available_firmware??"—"}
                    </td>
                    <td data-label=${this._l("ccu.state")}>
                      <span class="fw-state ${e.firmware_updatable?"updatable":""}">
                        ${e.firmware_update_state}
                      </span>
                    </td>
                    <td>
                      ${e.firmware_updatable?O`
                              <ha-button @click=${()=>this._handleUpdateFirmware(e)}>
                                ${this._l("ccu.update_firmware")}
                              </ha-button>
                            `:j}
                    </td>
                  </tr>
                `)}
            </tbody>
          </table>
        </div>
      </ha-card>
    `}_renderActionsCard(){return O`
      <ha-card>
        <div class="card-header">${this._l("ccu.actions")}</div>
        <div class="card-content">
          <div class="action-buttons">
            <ha-button @click=${this._fetchAll}>${this._l("ccu.refresh")}</ha-button>
            <ha-button @click=${this._handleCreateBackup} .disabled=${this._backupRunning}>
              ${this._l(this._backupRunning?"ccu.backup_running":"ccu.create_backup")}
            </ha-button>
          </div>
        </div>
      </ha-card>
    `}_toggleSignalSort(e){this._signalSortColumn===e?this._signalSortAsc=!this._signalSortAsc:(this._signalSortColumn=e,this._signalSortAsc=!0)}_toggleFirmwareSort(e){this._firmwareSortColumn===e?this._firmwareSortAsc=!this._firmwareSortAsc:(this._firmwareSortColumn=e,this._firmwareSortAsc=!0)}_sortIcon(e,t){return("signal"===e?this._signalSortColumn:this._firmwareSortColumn)!==t?"":("signal"===e?this._signalSortAsc:this._firmwareSortAsc)?" ▲":" ▼"}_compareValues(e,t){return null==e?null==t?0:-1:null==t?1:"boolean"==typeof e&&"boolean"==typeof t?Number(e)-Number(t):"number"==typeof e&&"number"==typeof t?e-t:String(e).localeCompare(String(t))}static{this.styles=[Se,n`
      :host {
        display: flex;
        flex-direction: column;
        gap: 16px;
      }

      .sub-tab-bar {
        display: flex;
        gap: 4px;
        border-bottom: 2px solid var(--divider-color);
        padding-bottom: 0;
        margin-bottom: 4px;
      }

      .sub-tab {
        padding: 8px 16px;
        border: none;
        background: none;
        font-size: 14px;
        font-weight: 500;
        color: var(--secondary-text-color);
        cursor: pointer;
        border-bottom: 2px solid transparent;
        margin-bottom: -2px;
        transition:
          color 0.2s,
          border-color 0.2s;
        font-family: inherit;
        display: flex;
        align-items: center;
        gap: 6px;
      }

      .sub-tab:hover {
        color: var(--primary-text-color);
      }

      .sub-tab.active {
        color: var(--primary-color);
        border-bottom-color: var(--primary-color);
      }

      .tab-badge {
        font-size: 11px;
        min-width: 18px;
        height: 18px;
        line-height: 18px;
        text-align: center;
        padding: 0 5px;
        border-radius: 9px;
        background: var(--warning-color, #ff9800);
        color: #fff;
        font-weight: 600;
      }

      .empty-hint {
        color: var(--secondary-text-color);
        font-size: 14px;
        padding: 8px 0;
      }

      ha-card {
        border-radius: var(--ha-card-border-radius, 12px);
        background: var(--ha-card-background, var(--card-background-color, #fff));
        box-shadow: var(--ha-card-box-shadow, 0 2px 6px rgba(0, 0, 0, 0.1));
        overflow: hidden;
      }

      .card-header {
        display: flex;
        align-items: center;
        gap: 8px;
      }

      .badge {
        font-size: 11px;
        font-weight: 500;
        padding: 2px 8px;
        border-radius: 12px;
        white-space: nowrap;
        background: rgba(var(--rgb-primary-color, 3, 169, 244), 0.15);
        color: var(--primary-color);
      }

      .badge.warning {
        background: rgba(var(--rgb-amber, 255, 152, 0), 0.15);
        color: var(--warning-color, #ff9800);
      }

      .badge.error {
        background: rgba(var(--rgb-red, 244, 67, 54), 0.15);
        color: var(--error-color, #db4437);
      }

      .kv-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
        gap: 12px;
      }

      .kv-item {
        display: flex;
        flex-direction: column;
        gap: 2px;
      }

      .kv-label {
        font-size: 12px;
        color: var(--secondary-text-color);
        text-transform: uppercase;
        letter-spacing: 0.5px;
      }

      .kv-value {
        font-size: 16px;
        font-weight: 500;
      }

      .stat-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
        gap: 16px;
      }

      .stat-item {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 12px;
        border-radius: 8px;
        background: var(--secondary-background-color);
      }

      .stat-item.warning {
        background: rgba(var(--rgb-amber, 255, 152, 0), 0.1);
      }

      .stat-item.error {
        background: rgba(var(--rgb-red, 244, 67, 54), 0.1);
      }

      .stat-value {
        font-size: 28px;
        font-weight: 500;
      }

      .stat-label {
        font-size: 12px;
        color: var(--secondary-text-color);
        text-transform: uppercase;
        margin-top: 4px;
      }

      .status-badges {
        display: flex;
        gap: 8px;
        margin-top: 12px;
        flex-wrap: wrap;
      }

      .status-badge {
        font-size: 12px;
        padding: 4px 10px;
        border-radius: 12px;
        font-weight: 500;
      }

      .status-badge.has-backup {
        background: rgba(var(--rgb-green, 76, 175, 80), 0.15);
        color: var(--success-color, #4caf50);
      }

      .install-mode-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
        gap: 16px;
      }

      .install-mode-item {
        display: flex;
        flex-direction: column;
        gap: 8px;
        padding: 12px;
        border-radius: 8px;
        background: var(--secondary-background-color);
      }

      .install-mode-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
      }

      .install-mode-label {
        font-weight: 500;
      }

      .install-mode-status {
        font-size: 12px;
        padding: 2px 8px;
        border-radius: 8px;
        background: var(--secondary-background-color);
      }

      .install-mode-status.active {
        background: rgba(var(--rgb-green, 76, 175, 80), 0.15);
        color: var(--success-color, #4caf50);
      }

      .install-mode-remaining {
        font-size: 13px;
        color: var(--secondary-text-color);
      }

      .filter-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
        align-items: end;
        margin-bottom: 12px;
      }

      .filter-search {
        flex: 1 1 200px;
        min-width: min(200px, 100%);
      }

      .filter-selects {
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
      }

      .filter-selects ha-select {
        min-width: 140px;
      }

      .filter-count {
        font-size: 12px;
        color: var(--secondary-text-color);
        margin-bottom: 8px;
      }

      .table-wrapper {
        overflow-x: auto;
      }

      table {
        width: 100%;
        border-collapse: collapse;
        font-size: 13px;
      }

      thead th {
        text-align: left;
        padding: 8px 12px;
        font-size: 12px;
        font-weight: 500;
        color: var(--secondary-text-color);
        text-transform: uppercase;
        letter-spacing: 0.5px;
        border-bottom: 2px solid var(--divider-color);
        cursor: pointer;
        user-select: none;
        white-space: nowrap;
      }

      tbody td {
        padding: 8px 12px;
        border-bottom: 1px solid var(--divider-color);
      }

      tbody tr:last-child td {
        border-bottom: none;
      }

      tbody tr:hover {
        background: var(--secondary-background-color);
      }

      .device-name {
        font-weight: 500;
        max-width: 200px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .unreachable-row {
        opacity: 0.6;
      }

      .updatable-row {
        background: rgba(var(--rgb-blue, 33, 150, 243), 0.05);
      }

      .status-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
      }

      .status-dot.online {
        background: var(--success-color, #4caf50);
      }

      .status-dot.offline {
        background: var(--error-color, #db4437);
      }

      .warn-text {
        color: var(--warning-color, #ff9800);
      }

      .fw-state.updatable {
        color: var(--info-color, #2196f3);
        font-weight: 500;
      }

      .msg-type {
        font-size: 12px;
        padding: 2px 8px;
        border-radius: 8px;
        white-space: nowrap;
      }

      .msg-type-0 {
        background: rgba(var(--rgb-blue, 33, 150, 243), 0.15);
        color: var(--info-color, #2196f3);
      }

      .msg-type-1 {
        background: rgba(var(--rgb-amber, 255, 152, 0), 0.15);
        color: var(--warning-color, #ff9800);
      }

      .msg-type-2 {
        background: rgba(var(--rgb-red, 244, 67, 54), 0.15);
        color: var(--error-color, #db4437);
      }

      .timestamp-cell {
        white-space: nowrap;
        font-size: 12px;
        color: var(--secondary-text-color);
      }

      .action-bar {
        margin-bottom: 12px;
      }

      .action-buttons {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
      }

      @media (max-width: 600px) {
        .sub-tab-bar {
          overflow-x: auto;
          -webkit-overflow-scrolling: touch;
          scrollbar-width: none;
        }

        .sub-tab-bar::-webkit-scrollbar {
          display: none;
        }

        .sub-tab {
          padding: 8px 10px;
          font-size: 13px;
          white-space: nowrap;
        }

        .kv-grid {
          grid-template-columns: 1fr 1fr;
        }

        .install-mode-grid {
          grid-template-columns: 1fr;
        }

        .filter-bar {
          flex-direction: column;
          gap: 8px;
        }

        .filter-search {
          min-width: 0;
          flex: 1 1 auto;
          width: 100%;
        }

        .filter-selects {
          width: 100%;
          gap: 8px;
        }

        .filter-selects ha-select {
          min-width: 0;
          flex: 1;
        }

        /* Tables as card list on mobile */
        table,
        thead,
        tbody,
        th,
        td,
        tr {
          display: block;
        }

        thead {
          display: none;
        }

        tbody tr {
          border: 1px solid var(--divider-color);
          border-radius: 8px;
          padding: 12px;
          margin-bottom: 8px;
          background: var(--card-background-color, #fff);
        }

        tbody tr:hover {
          background: var(--secondary-background-color);
        }

        tbody td {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 4px 0;
          border-bottom: none;
          font-size: 13px;
        }

        tbody td::before {
          content: attr(data-label);
          font-weight: 500;
          font-size: 12px;
          color: var(--secondary-text-color);
          text-transform: uppercase;
          margin-right: 8px;
          flex-shrink: 0;
        }

        tbody td:empty {
          display: none;
        }

        .device-name {
          max-width: none;
          font-size: 14px;
        }

        .action-buttons {
          flex-direction: column;
        }

        .action-buttons ha-button {
          width: 100%;
        }
      }
    `]}};e([he({attribute:!1})],Ki.prototype,"hass",void 0),e([he()],Ki.prototype,"entryId",void 0),e([_e()],Ki.prototype,"_subTab",void 0),e([_e()],Ki.prototype,"_sysInfo",void 0),e([_e()],Ki.prototype,"_installMode",void 0),e([_e()],Ki.prototype,"_signalDevices",void 0),e([_e()],Ki.prototype,"_firmware",void 0),e([_e()],Ki.prototype,"_inboxDevices",void 0),e([_e()],Ki.prototype,"_serviceMessages",void 0),e([_e()],Ki.prototype,"_alarmMessages",void 0),e([_e()],Ki.prototype,"_loading",void 0),e([_e()],Ki.prototype,"_error",void 0),e([_e()],Ki.prototype,"_backupRunning",void 0),e([_e()],Ki.prototype,"_refreshingFirmware",void 0),e([_e()],Ki.prototype,"_signalSortColumn",void 0),e([_e()],Ki.prototype,"_signalSortAsc",void 0),e([_e()],Ki.prototype,"_signalFilter",void 0),e([_e()],Ki.prototype,"_signalInterfaceFilter",void 0),e([_e()],Ki.prototype,"_signalReachableFilter",void 0),e([_e()],Ki.prototype,"_signalBatteryFilter",void 0),e([_e()],Ki.prototype,"_firmwareSortColumn",void 0),e([_e()],Ki.prototype,"_firmwareSortAsc",void 0),e([_e()],Ki.prototype,"_firmwareFilter",void 0),e([_e()],Ki.prototype,"_firmwareStateFilter",void 0),Ki=ji=e([we("hm-ccu-dashboard")],Ki);var Gi=Object.freeze({__proto__:null,get HmCcuDashboard(){return Ki}});const Yi=new Set(["not_an_archive","no_info","no_firmware","too_large","needs_newer_system","refused_by_system","source_unavailable"]);let Zi=class extends oe{constructor(){super(...arguments),this.entryId="",this._files=[],this._loading=!0,this._error="",this._busy="",this._offers=null,this._changelogId="",this._changelog=null}updated(e){e.has("entryId")&&this.entryId&&(this._offers=null,this._changelogId="",this._fetch())}_l(e,t){return Bt(this.hass,`firmware_files.${e}`,t)}async _fetch(){const e=this.entryId;this._loading=!0,this._error="";try{const t=await async function(e,t){return(await e.callWS({type:"homematicip_local/ccu/list_firmware_files",entry_id:t})).files}(this.hass,e);if(e!==this.entryId)return;this._files=t.sort((e,t)=>e.name.localeCompare(t.name))}catch(t){if(e!==this.entryId)return;this._files=[],this._error=this._reason(t)}this._loading=!1}_reason(e){const{code:t,translation_placeholders:i}=e??{};return"string"==typeof t&&Yi.has(t)?this._l(`errors.${t}`,{version:i?.min_system_version??"?"}):Ee(e)}async _change(e,t,i){if(this._busy)return;const s=this.entryId;this._busy=e;try{const{file:e,refresh_failed:a}=await t();let r=this._l(i,{name:e.name,version:e.version});if(a.length&&(r+=` ${this._l("refresh_failed",{interfaces:a.join(", ")})}`),qt(this,{message:r}),s!==this.entryId)return;this._changelogId===e.id&&(this._changelogId=""),this._offers=this._offers?.map(t=>t.name.toLowerCase()===e.name.toLowerCase()?{...t,stored:"stored"===i&&t.version===e.version}:t)??null,await this._fetch()}catch(e){qt(this,{message:this._reason(e),duration:1e4})}finally{this._busy=""}}_pickFile(){this.renderRoot.querySelector("input[type=file]").click()}async _handleFile(e){const t=e.target,i=t.files?.[0];t.value="",i&&await this._change("upload",()=>async function(e,t,i){if(!e.fetchWithAuth)throw new Error("fetchWithAuth is not available");const s=new FormData;s.append("file",i);const a=await e.fetchWithAuth("/api/file_upload",{method:"POST",body:s});if(413===a.status)throw{code:"too_large",message:"File is too large"};if(!a.ok)throw new Error(`Upload failed: HTTP ${a.status}`);const{file_id:r}=await a.json();return e.callWS({type:"homematicip_local/ccu/upload_firmware_file",entry_id:t,upload_id:r})}(this.hass,this.entryId,i),"stored")}async _handleDelete(e){await Zt(0,{title:this._l("delete_title"),text:this._l("delete_text",{name:e.name,version:e.version}),confirmText:this._l("delete"),dismissText:Bt(this.hass,"common.cancel"),destructive:!0})&&await this._change(`delete:${e.id}`,()=>async function(e,t,i){return e.callWS({type:"homematicip_local/ccu/delete_firmware_file",entry_id:t,file_id:i})}(this.hass,this.entryId,e.id),"deleted")}async _handleSearch(){if(this._busy)return;const e=this.entryId;this._busy="search";try{const t=await async function(e,t){return(await e.callWS({type:"homematicip_local/ccu/list_firmware_offers",entry_id:t})).offers}(this.hass,e);e===this.entryId&&(this._offers=t)}catch(e){qt(this,{message:this._reason(e),duration:1e4})}finally{this._busy=""}}async _toggleChangelog(e){if(this._changelogId===e.id)return void(this._changelogId="");let t;this._changelogId=e.id,this._changelog=null;try{t=await async function(e,t,i){return(await e.callWS({type:"homematicip_local/ccu/get_firmware_changelog",entry_id:t,file_id:i})).text}(this.hass,this.entryId,e.id)||this._l("no_changelog")}catch(e){t=this._reason(e)}this._changelogId===e.id&&(this._changelog=t)}render(){return this.entryId?O`
      <ha-card>
        <div class="card-header">
          <span>${this._l("title")}</span>
          <input type="file" accept=".tgz,.tar.gz,.gz" hidden @change=${this._handleFile} />
          <ha-button class="upload" .disabled=${""!==this._busy} @click=${this._pickFile}>
            ${this._l("upload"===this._busy?"uploading":"upload")}
          </ha-button>
        </div>
        <div class="card-content">
          <p class="hint">${this._l("description")}</p>
          ${this._renderFiles()}
        </div>
      </ha-card>
      <ha-card>
        <div class="card-header">
          <span>${this._l("offers_title")}</span>
          <ha-button class="search" .disabled=${""!==this._busy} @click=${this._handleSearch}>
            ${this._l("search"===this._busy?"searching":"search")}
          </ha-button>
        </div>
        <div class="card-content">
          <p class="hint">${this._l("offers_description")}</p>
          ${this._renderOffers()}
        </div>
      </ha-card>
    `:O`<div class="empty-state">
        ${Bt(this.hass,"device_list.no_entry_selected")}
      </div>`}_renderFiles(){return this._error?O`<div class="error" role="alert">${this._error}</div>
        <ha-button class="retry" @click=${this._fetch}>
          ${Bt(this.hass,"common.retry")}
        </ha-button>`:this._loading&&0===this._files.length?O`<div class="loading">${Bt(this.hass,"common.loading")}</div>`:0===this._files.length?O`<div class="empty-state">${this._l("empty")}</div>`:O`
      <div class="table-wrap">
        <table class="files">
          <thead>
            <tr>
              <th>${this._l("device_type")}</th>
              <th>${this._l("version")}</th>
              <th>${this._l("min_system_version")}</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            ${this._files.map(e=>O`
                <tr data-id=${e.id}>
                  <td>${e.name}</td>
                  <td>${e.version}</td>
                  <td>${e.min_system_version??"—"}</td>
                  <td class="actions">
                    <ha-button
                      class="changelog-button"
                      aria-expanded=${this._changelogId===e.id?"true":"false"}
                      @click=${()=>this._toggleChangelog(e)}
                    >
                      ${this._l("changelog")}
                    </ha-button>
                    <ha-button
                      class="destructive"
                      .disabled=${""!==this._busy}
                      @click=${()=>this._handleDelete(e)}
                    >
                      ${this._l(this._busy===`delete:${e.id}`?"deleting":"delete")}
                    </ha-button>
                  </td>
                </tr>
                ${this._changelogId===e.id?O`<tr class="changelog-row">
                        <td colspan="4">
                          <pre>${this._changelog??Bt(this.hass,"common.loading")}</pre>
                        </td>
                      </tr>`:j}
              `)}
          </tbody>
        </table>
      </div>
    `}_renderOffers(){return null===this._offers?j:0===this._offers.length?O`<div class="empty-state">${this._l("no_offers")}</div>`:O`
      <div class="table-wrap">
        <table class="offers">
          <thead>
            <tr>
              <th>${this._l("device_type")}</th>
              <th>${this._l("installed_version")}</th>
              <th>${this._l("version")}</th>
              <th>${this._l("devices")}</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            ${this._offers.map(e=>O`
                <tr data-name=${e.name}>
                  <td>${e.name}</td>
                  <td>${e.installed_version}</td>
                  <td>${e.version}</td>
                  <td>${e.device_count}</td>
                  <td class="actions">
                    ${e.stored?O`<span class="badge success">${this._l("already_stored")}</span>`:O`<ha-button
                            .disabled=${""!==this._busy}
                            @click=${()=>this._change(`download:${e.name}`,()=>async function(e,t,i){return e.callWS({type:"homematicip_local/ccu/download_firmware_offer",entry_id:t,name:i})}(this.hass,this.entryId,e.name),"stored")}
                          >
                            ${this._l(this._busy===`download:${e.name}`?"fetching":"fetch")}
                          </ha-button>`}
                  </td>
                </tr>
              `)}
          </tbody>
        </table>
      </div>
    `}static{this.styles=[Se,n`
      :host {
        display: flex;
        flex-direction: column;
        gap: 16px;
      }

      ha-card {
        border-radius: var(--ha-card-border-radius, 12px);
        background: var(--ha-card-background, var(--card-background-color, #fff));
        box-shadow: var(--ha-card-box-shadow, 0 2px 6px rgba(0, 0, 0, 0.1));
        overflow: hidden;
      }

      .card-header {
        gap: 8px;
        flex-wrap: wrap;
      }

      .hint {
        margin: 0 0 12px;
        font-size: 14px;
        color: var(--secondary-text-color);
      }

      .table-wrap {
        overflow-x: auto;
      }

      table {
        width: 100%;
        border-collapse: collapse;
        font-size: 14px;
      }

      th,
      td {
        padding: 6px 8px;
        text-align: left;
        border-bottom: 1px solid var(--divider-color);
      }

      th {
        font-weight: 500;
        color: var(--secondary-text-color);
      }

      .actions {
        text-align: right;
        white-space: nowrap;
      }

      pre {
        margin: 0;
        max-height: 320px;
        overflow: auto;
        white-space: pre-wrap;
        font-family: inherit;
        font-size: 13px;
      }

      .destructive {
        --ha-button-color: var(--error-color, #db4437);
      }

      @media (max-width: 600px) {
        .actions {
          white-space: normal;
        }

        .card-content {
          padding: 0 8px 12px;
        }

        th,
        td {
          padding: 6px 4px;
          font-size: 13px;
        }
      }
    `]}};e([he({attribute:!1})],Zi.prototype,"hass",void 0),e([he()],Zi.prototype,"entryId",void 0),e([_e()],Zi.prototype,"_files",void 0),e([_e()],Zi.prototype,"_loading",void 0),e([_e()],Zi.prototype,"_error",void 0),e([_e()],Zi.prototype,"_busy",void 0),e([_e()],Zi.prototype,"_offers",void 0),e([_e()],Zi.prototype,"_changelogId",void 0),e([_e()],Zi.prototype,"_changelog",void 0),Zi=e([we("hm-firmware-files")],Zi);var qi,Qi=Object.freeze({__proto__:null,get HmFirmwareFiles(){return Zi}});function Xi(e,t){return e?e[t]??e[t.split("-")[0]]??e.en??Object.values(e)[0]??"":""}let Ji=class extends oe{constructor(){super(...arguments),this.entryId="",this._health=null,this._throttle=null,this._incidents=null,this._deviceStats=null,this._loading=!0,this._error="",this._features=null}static{qi=this}static{this._POLL_INTERVAL_FAST=5e3}static{this._POLL_INTERVAL_SLOW=3e4}static{this._STABLE_STATES=["RUNNING","running"]}updated(e){e.has("entryId")&&this.entryId&&(this._stopPolling(),this._fetchAll(),this._fetchFeatures())}disconnectedCallback(){super.disconnectedCallback(),this._stopPolling()}_isStableState(){return null!==this._health&&qi._STABLE_STATES.includes(this._health.central_state)}_scheduleNextPoll(){this._stopPolling();const e=this._isStableState()?qi._POLL_INTERVAL_SLOW:qi._POLL_INTERVAL_FAST;this._pollTimer=setTimeout(()=>this._fetchAll(),e)}_stopPolling(){void 0!==this._pollTimer&&(clearTimeout(this._pollTimer),this._pollTimer=void 0)}async _fetchAll(){if(this.entryId){null===this._deviceStats&&(this._loading=!0),this._error="";try{this._deviceStats=await async function(e,t){return e.callWS({type:"homematicip_local/integration/get_device_statistics",entry_id:t})}(this.hass,this.entryId);const[e,t,i]=await Promise.all([He(this.hass,this.entryId),je(this.hass,this.entryId),Ke(this.hass,this.entryId)]);this._health=e,this._throttle=t,this._incidents=i,this._entryEntityIds||await this._loadEntryEntityIds()}catch(e){this._error=Ee(e)}finally{this._loading=!1,this._scheduleNextPoll()}}}async _fetchFeatures(){const e=this.entryId;this._features=null;try{const t=await Ge(this.hass,e);e===this.entryId&&(this._features=t)}catch{}}_showFeatureOverview(){this.dispatchEvent(new CustomEvent("show-feature-overview",{bubbles:!0,composed:!0}))}_renderFeaturesCard(){const e=this._features;if(!e)return j;const t=this.hass.config.language??"en",i=Xi(e.catalog.variants[e.variant]?.name,t),s=Xi(e.catalog.paths[e.path]?.name,t)||e.path,a=e.features.filter(e=>e.available),r=a.filter(e=>"push"===e.delivery).length,n=a.length-r;return O`
      <ha-card class="features-card">
        <div class="card-header">${this._l("feature_overview.title")}</div>
        <div class="card-content">
          <div class="kv-grid">
            <div class="kv-item">
              <span class="kv-label">${this._l("feature_overview.variant")}</span>
              <span class="kv-value"
                >${i||this._l("feature_overview.variant_unknown")}</span
              >
            </div>
            <div class="kv-item">
              <span class="kv-label">${this._l("feature_overview.path")}</span>
              <span class="kv-value">${s}</span>
            </div>
            <div class="kv-item">
              <span class="kv-label">${this._l("feature_overview.available")}</span>
              <span class="kv-value available-count"
                >${this._l("feature_overview.available_of",{available:a.length,total:e.features.length})}</span
              >
            </div>
            <div class="kv-item">
              <span class="kv-label">${this._l("feature_overview.delivery_label")}</span>
              <span class="kv-value delivery-count"
                >${this._l("feature_overview.push_poll_count",{push:r,poll:n})}</span
              >
            </div>
          </div>
          <div class="card-actions-inline">
            <ha-button @click=${this._showFeatureOverview}
              >${this._l("feature_overview.show")}</ha-button
            >
          </div>
        </div>
      </ha-card>
    `}_l(e,t){return Bt(this.hass,e,t)}async _handleClearIncidents(){if(await Zt(0,{title:this._l("integration.clear_incidents_title"),text:this._l("integration.clear_incidents_text"),confirmText:this._l("integration.clear"),dismissText:this._l("common.cancel"),destructive:!0}))try{await async function(e,t){return e.callWS({type:"homematicip_local/integration/clear_incidents",entry_id:t})}(this.hass,this.entryId),qt(this,{message:this._l("integration.incidents_cleared")}),this._incidents=await Ke(this.hass,this.entryId)}catch{qt(this,{message:this._l("integration.action_failed")})}}async _handleClearCache(){if(await Zt(0,{title:this._l("integration.clear_cache_title"),text:this._l("integration.clear_cache_text"),confirmText:this._l("integration.clear"),dismissText:this._l("common.cancel"),destructive:!0}))try{await async function(e,t){return e.callWS({type:"homematicip_local/integration/clear_cache",entry_id:t})}(this.hass,this.entryId),qt(this,{message:this._l("integration.cache_cleared")})}catch{qt(this,{message:this._l("integration.action_failed")})}}render(){return this.entryId?this._loading?O`<div class="loading">${this._l("common.loading")}</div>`:this._error?O`<div class="error">${this._error}</div>`:O`
      ${this._renderHealthCard()} ${this._renderFeaturesCard()} ${this._renderDeviceStatsCard()}
      ${this._renderRadioLevelsCard()} ${this._renderThrottleCard()} ${this._renderIncidentsCard()}
      ${this._renderActionsCard()}
    `:O`<div class="empty-state">${this._l("device_list.no_entry_selected")}</div>`}async _loadEntryEntityIds(){this._entryEntityIds=await async function(e,t){try{const i=await e.callWS({type:"config/entity_registry/list"});return new Set(i.filter(e=>e.config_entry_id===t).map(e=>e.entity_id))}catch{return}}(this.hass,this.entryId)}_renderRadioLevelsCard(){const e=function(e,t){if(!e)return[];const i=new Map;for(const[s,a]of Object.entries(e)){if(!s.startsWith("sensor."))continue;const e=s.endsWith("_duty_cycle_level"),r=s.endsWith("_carrier_sense_level");if(!e&&!r)continue;if(t&&!t.has(s))continue;const n=a.attributes,o=n?.friendly_name||s,l=s.replace(/_(?:duty_cycle|carrier_sense)_level$/,""),d=o.replace(/\s*Duty Cycle Level$/i,"").replace(/\s*Carrier Sense Level$/i,"").replace(/\s*DutyCycle Level$/i,"").replace(/\s*CarrierSense Level$/i,"");i.has(l)||i.set(l,{name:d,dutyCycle:null,carrierSense:null});const c=i.get(l),h=parseFloat(a.state);isNaN(h)||(e&&(c.dutyCycle=h),r&&(c.carrierSense=h))}return[...i.values()].sort((e,t)=>e.name.localeCompare(t.name))}(this.hass.states,this._entryEntityIds);return 0===e.length?j:O`
      <ha-card>
        <div class="card-header">${this._l("integration.radio_levels")}</div>
        <div class="card-content">
          <div class="radio-list">
            ${e.map(e=>{return O`
                <div class="radio-row">
                  <ha-icon .icon=${"mdi:radio-tower"} class="radio-icon"></ha-icon>
                  <span class="radio-name">${e.name}</span>
                  <span class="radio-values">
                    ${null!==e.dutyCycle?O`<span class="level-${t=e.dutyCycle,null===t?"":t>=80?"error":t>=60?"warning":""}"
                            >DC: ${e.dutyCycle}%</span
                          >`:j}
                    ${null!==e.dutyCycle&&null!==e.carrierSense?O` · `:j}
                    ${null!==e.carrierSense?O`<span class="level-${function(e){return null===e?"":e>=10?"error":""}(e.carrierSense)}"
                            >CS: ${e.carrierSense}%</span
                          >`:j}
                  </span>
                </div>
              `;var t})}
          </div>
        </div>
      </ha-card>
    `}_renderHealthCard(){return this._health?O`
      <ha-card>
        <div class="card-header">${this._l("integration.system_health")}</div>
        <div class="card-content">
          <div class="kv-grid">
            <div class="kv-item">
              <span class="kv-label">${this._l("integration.central_state")}</span>
              <span class="kv-value">${this._health.central_state}</span>
            </div>
            <div class="kv-item">
              <span class="kv-label">${this._l("integration.health_score")}</span>
              <span class="kv-value health-score"
                >${this._formatScore(this._health.overall_health_score)}</span
              >
            </div>
          </div>
        </div>
      </ha-card>
    `:j}_renderDeviceStatsCard(){if(!this._deviceStats)return j;const e=this._deviceStats;return O`
      <ha-card>
        <div class="card-header">${this._l("integration.device_statistics")}</div>
        <div class="card-content">
          <div class="stat-grid">
            <div class="stat-item">
              <span class="stat-value">${e.total_devices}</span>
              <span class="stat-label">${this._l("integration.total_devices")}</span>
            </div>
            <div class="stat-item ${e.unreachable_devices>0?"warning":""}">
              <span class="stat-value">${e.unreachable_devices}</span>
              <span class="stat-label">${this._l("integration.unreachable")}</span>
            </div>
            <div class="stat-item ${e.firmware_updatable_devices>0?"info":""}">
              <span class="stat-value">${e.firmware_updatable_devices}</span>
              <span class="stat-label">${this._l("integration.firmware_updatable")}</span>
            </div>
          </div>
          ${Object.keys(e.by_interface).length>1?O`
                  <div class="interface-breakdown">
                    ${Object.entries(e.by_interface).map(([e,t])=>O`
                        <div class="interface-row">
                          <span class="interface-name">${e}</span>
                          <span class="interface-stats">
                            ${t.total} ${this._l("integration.total_short")}
                            ${t.unreachable>0?O`,
                                    <span class="warn-text"
                                      >${t.unreachable}
                                      ${this._l("integration.unreachable_short")}</span
                                    >`:j}
                          </span>
                        </div>
                      `)}
                  </div>
                `:j}
        </div>
      </ha-card>
    `}_renderThrottleCard(){return this._throttle&&0!==Object.keys(this._throttle).length?O`
      <ha-card>
        <div class="card-header">${this._l("integration.command_throttle")}</div>
        <div class="card-content">
          ${Object.entries(this._throttle).map(([e,t])=>O`
              <div class="throttle-section">
                <div class="throttle-interface">${e}</div>
                <div class="kv-grid">
                  <div class="kv-item">
                    <span class="kv-label">${this._l("integration.enabled")}</span>
                    <span class="kv-value"
                      >${this._l(t.is_enabled?"common.yes":"common.no")}</span
                    >
                  </div>
                  <div class="kv-item">
                    <span class="kv-label">${this._l("integration.interval")}</span>
                    <span class="kv-value">${t.interval}s</span>
                  </div>
                  <div class="kv-item">
                    <span class="kv-label">${this._l("integration.queue_size")}</span>
                    <span class="kv-value">${t.queue_size}</span>
                  </div>
                  <div class="kv-item">
                    <span class="kv-label">${this._l("integration.throttled")}</span>
                    <span class="kv-value">${t.throttled_count}</span>
                  </div>
                  <div class="kv-item">
                    <span class="kv-label">${this._l("integration.burst_count")}</span>
                    <span class="kv-value">${t.burst_count}</span>
                  </div>
                </div>
              </div>
            `)}
        </div>
      </ha-card>
    `:j}_renderIncidentsCard(){if(!this._incidents)return j;const{incidents:e,summary:t}=this._incidents;return O`
      <ha-card>
        <div class="card-header">
          <span>${this._l("integration.incidents")}</span>
          <span class="badge">${t.total_incidents}</span>
        </div>
        <div class="card-content">
          ${0===e.length?O`<div class="empty-state">${this._l("integration.no_incidents")}</div>`:O`
                  <div class="incident-list">
                    ${e.map(e=>O`
                        <div class="incident-row severity-${e.severity??"info"}">
                          <span class="incident-type">${e.type}</span>
                          <span class="incident-message">${e.message}</span>
                          <span class="incident-time"
                            >${this._formatTimestamp(String(e.timestamp??""))}</span
                          >
                        </div>
                      `)}
                  </div>
                `}
          ${e.length>0?O`
                  <div class="action-bar">
                    <ha-button class="destructive" @click=${this._handleClearIncidents}>
                      ${this._l("integration.clear_incidents")}
                    </ha-button>
                  </div>
                `:j}
        </div>
      </ha-card>
    `}_renderActionsCard(){return O`
      <ha-card>
        <div class="card-header">${this._l("integration.actions")}</div>
        <div class="card-content">
          <div class="action-buttons">
            <ha-button @click=${this._fetchAll}>${this._l("integration.refresh")}</ha-button>
            <ha-button class="destructive" @click=${this._handleClearCache}>
              ${this._l("integration.clear_cache")}
            </ha-button>
          </div>
        </div>
      </ha-card>
    `}_formatScore(e){return`${Math.round(e<=1?100*e:e)}%`}_formatTimestamp(e){if(!e)return"";try{return new Date(e).toLocaleString(this.hass.config.language||"en")}catch{return e}}static{this.styles=[Se,n`
      :host {
        display: flex;
        flex-direction: column;
        gap: 16px;
      }

      ha-card {
        border-radius: var(--ha-card-border-radius, 12px);
        background: var(--ha-card-background, var(--card-background-color, #fff));
        box-shadow: var(--ha-card-box-shadow, 0 2px 6px rgba(0, 0, 0, 0.1));
        overflow: hidden;
      }

      .card-header {
        display: flex;
        align-items: center;
        gap: 8px;
      }

      .badge {
        font-size: 12px;
        padding: 2px 8px;
        border-radius: 12px;
        background: var(--primary-color);
        color: #fff;
      }

      .card-actions-inline {
        display: flex;
        justify-content: flex-end;
        margin-top: 12px;
      }

      .kv-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
        gap: 12px;
      }

      .kv-item {
        display: flex;
        flex-direction: column;
        gap: 2px;
      }

      .kv-label {
        font-size: 12px;
        color: var(--secondary-text-color);
        text-transform: uppercase;
        letter-spacing: 0.5px;
      }

      .kv-value {
        font-size: 16px;
        font-weight: 500;
      }

      .health-score {
        color: var(--success-color, #4caf50);
      }

      .stat-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
        gap: 16px;
        margin-bottom: 16px;
      }

      .stat-item {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 12px;
        border-radius: 8px;
        background: var(--secondary-background-color);
      }

      .stat-item.warning {
        background: rgba(var(--rgb-amber, 255, 152, 0), 0.1);
      }

      .stat-item.info {
        background: rgba(var(--rgb-blue, 33, 150, 243), 0.1);
      }

      .stat-value {
        font-size: 28px;
        font-weight: 500;
      }

      .stat-label {
        font-size: 12px;
        color: var(--secondary-text-color);
        text-transform: uppercase;
        margin-top: 4px;
      }

      .interface-breakdown {
        border-top: 1px solid var(--divider-color);
        padding-top: 12px;
      }

      .interface-row {
        display: flex;
        justify-content: space-between;
        padding: 4px 0;
        font-size: 13px;
      }

      .interface-name {
        font-weight: 500;
      }

      .warn-text {
        color: var(--warning-color, #ff9800);
      }

      .throttle-section {
        margin-bottom: 16px;
      }

      .throttle-section:last-child {
        margin-bottom: 0;
      }

      .throttle-interface {
        font-weight: 500;
        font-size: 14px;
        margin-bottom: 8px;
        padding-bottom: 4px;
        border-bottom: 1px solid var(--divider-color);
      }

      .incident-list {
        display: flex;
        flex-direction: column;
        gap: 8px;
        max-height: 400px;
        overflow-y: auto;
      }

      .incident-row {
        display: grid;
        grid-template-columns: auto 1fr auto;
        gap: 12px;
        align-items: center;
        padding: 8px 12px;
        border-radius: 6px;
        font-size: 13px;
        background: var(--secondary-background-color);
      }

      .incident-row.severity-error {
        border-left: 3px solid var(--error-color, #db4437);
      }

      .incident-row.severity-warning {
        border-left: 3px solid var(--warning-color, #ff9800);
      }

      .incident-row.severity-info {
        border-left: 3px solid var(--info-color, #2196f3);
      }

      .incident-type {
        font-weight: 500;
        white-space: nowrap;
      }

      .incident-message {
        color: var(--secondary-text-color);
        overflow: hidden;
        text-overflow: ellipsis;
      }

      .incident-time {
        font-size: 11px;
        color: var(--secondary-text-color);
        white-space: nowrap;
      }

      .radio-list {
        display: flex;
        flex-direction: column;
        gap: 8px;
      }

      .loom-hint {
        margin: 0;
        color: var(--secondary-text-color);
        line-height: 1.5;
      }

      .radio-row {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 8px 12px;
        border-radius: 6px;
        background: var(--secondary-background-color);
        font-size: 14px;
      }

      .radio-icon {
        color: var(--secondary-text-color);
        --ha-icon-display-size: 20px;
        flex-shrink: 0;
      }

      .radio-name {
        flex: 1;
        font-weight: 500;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }

      .radio-values {
        flex-shrink: 0;
        font-size: 13px;
        color: var(--secondary-text-color);
      }

      .level-warning {
        color: var(--warning-color, #ff9800);
        font-weight: 500;
      }

      .level-error {
        color: var(--error-color, #db4437);
        font-weight: 500;
      }

      .action-buttons {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
      }

      .destructive {
        --ha-button-color: var(--error-color, #db4437);
      }

      @media (max-width: 600px) {
        .stat-grid {
          grid-template-columns: repeat(3, 1fr);
        }

        .incident-row {
          grid-template-columns: 1fr;
          gap: 4px;
        }

        .kv-grid {
          grid-template-columns: 1fr 1fr;
        }
      }
    `]}};e([he({attribute:!1})],Ji.prototype,"hass",void 0),e([he()],Ji.prototype,"entryId",void 0),e([_e()],Ji.prototype,"_health",void 0),e([_e()],Ji.prototype,"_throttle",void 0),e([_e()],Ji.prototype,"_incidents",void 0),e([_e()],Ji.prototype,"_deviceStats",void 0),e([_e()],Ji.prototype,"_loading",void 0),e([_e()],Ji.prototype,"_error",void 0),e([_e()],Ji.prototype,"_entryEntityIds",void 0),e([_e()],Ji.prototype,"_features",void 0),Ji=qi=e([we("hm-integration-dashboard")],Ji);var es=Object.freeze({__proto__:null,get HmIntegrationDashboard(){return Ji}});const ts={enable_sysvar_scan:"feature_overview.config.enable_sysvar_scan",enable_program_scan:"feature_overview.config.enable_program_scan",SYSVAR_VALUE_CHANGE:"feature_overview.config.sysvar_value_change",interfaces_requiring_periodic_refresh:"feature_overview.config.mqtt"},is={not_configured:"warning",missing_scope:"warning",addon_not_running:"warning",probe_failed:"warning",not_ready:"info"};function ss(e,t,i){const s=[];for(const[a,r]of Object.entries(e.variants))if(i||a===t)for(const e of r.paths)s.push(`${a}/${e}`);return s}function as(e){const t=new Map(e.catalog.features.map(e=>[e.key,e])),i=new Map;for(const t of e.catalog.features)i.has(t.group)||i.set(t.group,[]);for(const s of e.features){const e=t.get(s.key),a=e?.group??"other";i.has(a)||i.set(a,[]),i.get(a).push({state:s,feature:e})}return[...i].filter(([,e])=>e.length>0)}let rs=class extends oe{constructor(){super(...arguments),this.entryId="",this._overview=null,this._loading=!0,this._error="",this._compareAll=!1}updated(e){e.has("entryId")&&this.entryId&&this._fetch()}async _fetch(){this._loading=!0,this._error="";try{this._overview=await Ge(this.hass,this.entryId)}catch(e){this._overview=null,this._error=Ee(e)}finally{this._loading=!1}}_l(e,t){return Bt(this.hass,e,t)}get _language(){return this.hass.config.language??"en"}_text(e,t){return Xi(e,this._language)||t}_variantName(e,t){return this._text(e.variants[t]?.name,t)}_pathName(e,t){return this._text(e.paths[t]?.name,t)}render(){if(!this.entryId)return O`<div class="empty-state">${this._l("device_list.no_entry_selected")}</div>`;if(this._loading)return O`<div class="loading">${this._l("common.loading")}</div>`;if(this._error||!this._overview)return O`<div class="error">${this._error}</div>`;const e=this._overview,t=ss(e.catalog,e.variant,this._compareAll);return O`
      ${this._renderSystemCard(e)}
      <ha-card>
        <div class="card-header">
          <span>${this._l("feature_overview.features")}</span>
          <label class="compare-toggle">
            <ha-switch
              .checked=${this._compareAll}
              @change=${e=>{this._compareAll=e.target.checked}}
            ></ha-switch>
            <span>${this._l("feature_overview.compare_all")}</span>
          </label>
        </div>
        <div class="card-content">${this._renderTable(e,t)}</div>
      </ha-card>
    `}_renderSystemCard(e){const{catalog:t}=e,i=Xi(t.variants[e.variant]?.note,this._language),s=e.variant in t.variants?this._variantName(t,e.variant):this._l("feature_overview.variant_unknown");return O`
      <ha-card>
        <div class="card-header">${this._l("feature_overview.system")}</div>
        <div class="card-content">
          <div class="kv-grid">
            <div class="kv-item">
              <span class="kv-label">${this._l("feature_overview.variant")}</span>
              <span class="kv-value variant">${s}</span>
              ${i?O`<span class="kv-note">${i}</span>`:j}
            </div>
            <div class="kv-item">
              <span class="kv-label">${this._l("feature_overview.path")}</span>
              <span class="kv-value">${this._pathName(t,e.path)}</span>
            </div>
            ${e.backend?O`<div class="kv-item">
                    <span class="kv-label">${this._l("feature_overview.backend")}</span>
                    <span class="kv-value">${e.backend}</span>
                  </div>`:j}
            ${e.version?O`<div class="kv-item">
                    <span class="kv-label">${this._l("feature_overview.version")}</span>
                    <span class="kv-value">${e.version}</span>
                  </div>`:j}
            ${e.interfaces.length?O`<div class="kv-item">
                    <span class="kv-label">${this._l("feature_overview.interfaces")}</span>
                    <span class="kv-value interfaces">
                      ${e.interfaces.map(t=>O`<span
                            class="badge ${e.polled_interfaces.includes(t)?"warning":"success"}"
                            >${t} ·
                            ${this._l(e.polled_interfaces.includes(t)?"feature_overview.delivery.poll":"feature_overview.delivery.push")}</span
                          >`)}
                    </span>
                  </div>`:j}
            ${null!==e.value_change_supported?O`<div class="kv-item">
                    <span class="kv-label">${this._l("feature_overview.value_change")}</span>
                    <span class="kv-value"
                      >${this._l(e.value_change_supported?"feature_overview.value_change_yes":"feature_overview.value_change_no")}</span
                    >
                  </div>`:j}
          </div>
        </div>
      </ha-card>
    `}_renderTable(e,t){const i=`${e.variant}/${e.path}`,{catalog:s}=e;return O`
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th class="feature-col">${this._l("feature_overview.feature")}</th>
              <th class="state-col">${this._l("feature_overview.state")}</th>
              ${t.map(e=>{const[t,a]=e.split("/");return O`<th class="cmp ${e===i?"own":""}" data-column=${e}>
                  <span class="cmp-variant">${this._variantName(s,t)}</span>
                  <span class="cmp-path">${this._pathName(s,a)}</span>
                </th>`})}
            </tr>
          </thead>
          ${as(e).map(([s,a])=>O`
              <tbody>
                <tr class="group-row">
                  <th colspan=${2+t.length}>
                    ${this._l(`feature_overview.groups.${s}`)}
                  </th>
                </tr>
                ${a.map(s=>this._renderRow(e,s,t,i))}
              </tbody>
            `)}
        </table>
      </div>
      <div class="legend">
        <span><span class="cell supported">✓</span> ${this._l("feature_overview.supported")}</span>
        <span
          ><span class="cell conditional">◐</span> ${this._l("feature_overview.conditional")}</span
        >
        <span
          ><span class="cell unsupported">—</span> ${this._l("feature_overview.unsupported")}</span
        >
      </div>
    `}_renderRow(e,t,i,s){const{state:a,feature:r}=t;return O`
      <tr data-key=${a.key}>
        <td class="feature-col">
          <div class="feature-name">${this._text(r?.name,a.key)}</div>
          ${a.available?j:this._renderUnlock(e.catalog,a.unlock)}
        </td>
        <td class="state-col">${this._renderState(a)}</td>
        ${i.map(t=>{const i=r?.support[t],a=i?.status??"unsupported",n="conditional"===a?(i?.requires??[]).map(t=>this._unlockText(e.catalog,t)).join("; "):this._l(`feature_overview.${a}`);return O`<td class="cmp ${t===s?"own":""}">
            <span class="cell ${a}" title=${n}
              >${"supported"===a?"✓":"conditional"===a?"◐":"—"}</span
            >
          </td>`})}
      </tr>
    `}_renderState(e){if(!e.available){const t=e.reason??"not_supported_by_system";return O`<span class="badge reason ${is[t]??"muted"}"
        >${this._l(`feature_overview.reasons.${t}`)}</span
      >`}const t=void 0!==e.poll_interval_s&&"push"!==e.delivery?O`<span class="interval"
            >${this._l("feature_overview.every_seconds",{seconds:e.poll_interval_s})}</span
          >`:j;return O`<span class="badge delivery ${"push"===e.delivery?"success":"info"}"
        >${this._l(`feature_overview.delivery.${e.delivery}`)}</span
      >${t}`}_renderUnlock(e,t){if(0===t.length)return j;const i=t.filter(e=>"variant"===e.kind),s=t.filter(e=>"variant"!==e.kind);return O`<ul class="unlock">
      ${s.map(t=>O`<li>${this._unlockText(e,t)}</li>`)}
      ${i.length?O`<li>
              ${this._l("feature_overview.unlock.variants",{variants:i.map(t=>this._variantName(e,t.value)).join(", ")})}
            </li>`:j}
    </ul>`}_unlockText(e,t){const i=Xi(t.note,this._language);switch(t.kind){case"config":{const e=ts[t.value];return this._l("feature_overview.unlock.config",{name:e?this._l(e):t.value})}case"path":return this._l("feature_overview.unlock.path",{path:this._pathName(e,t.value)});case"variant":return this._l("feature_overview.unlock.variants",{variants:this._variantName(e,t.value)});case"addon":return i||this._l("feature_overview.unlock.addon",{name:t.value});case"scope":return this._l("feature_overview.unlock.scope",{name:t.value});default:return this._l("feature_overview.unlock.requires",{name:i||t.value})}}static{this.styles=[Se,n`
      :host {
        display: flex;
        flex-direction: column;
        gap: 16px;
      }

      ha-card {
        border-radius: var(--ha-card-border-radius, 12px);
        background: var(--ha-card-background, var(--card-background-color, #fff));
        box-shadow: var(--ha-card-box-shadow, 0 2px 6px rgba(0, 0, 0, 0.1));
        overflow: hidden;
      }

      .card-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        flex-wrap: wrap;
      }

      .compare-toggle {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 14px;
        font-weight: normal;
        cursor: pointer;
      }

      .kv-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
        gap: 12px;
      }

      .kv-item {
        display: flex;
        flex-direction: column;
        gap: 2px;
      }

      .kv-label {
        font-size: 12px;
        color: var(--secondary-text-color);
        text-transform: uppercase;
        letter-spacing: 0.5px;
      }

      .kv-value {
        font-size: 16px;
        font-weight: 500;
      }

      .kv-note {
        font-size: 12px;
        color: var(--secondary-text-color);
      }

      .interfaces {
        display: flex;
        flex-wrap: wrap;
        gap: 4px;
      }

      .table-wrap {
        overflow-x: auto;
      }

      table {
        width: 100%;
        border-collapse: collapse;
        font-size: 14px;
      }

      th,
      td {
        padding: 6px 8px;
        text-align: left;
        vertical-align: top;
        border-bottom: 1px solid var(--divider-color, #e0e0e0);
      }

      thead th {
        font-size: 12px;
        font-weight: 500;
        color: var(--secondary-text-color);
        vertical-align: bottom;
      }

      .group-row th {
        padding-top: 16px;
        font-size: 13px;
        font-weight: 500;
        color: var(--primary-color);
        text-transform: uppercase;
        letter-spacing: 0.5px;
      }

      .feature-col {
        min-width: 180px;
      }

      .state-col {
        white-space: nowrap;
      }

      .cmp {
        text-align: center;
        white-space: nowrap;
      }

      .cmp-variant,
      .cmp-path {
        display: block;
      }

      .cmp-path {
        font-weight: normal;
      }

      .cmp.own {
        background: rgba(var(--rgb-primary-color, 3, 169, 244), 0.1);
      }

      thead .cmp.own {
        color: var(--primary-color);
      }

      .cell.supported {
        color: var(--success-color, #4caf50);
      }

      .cell.conditional {
        color: var(--warning-color, #ff9800);
        cursor: help;
      }

      .cell.unsupported {
        color: var(--disabled-text-color, #9e9e9e);
      }

      .badge.muted {
        background: rgba(var(--rgb-disabled-color, 158, 158, 158), 0.2);
        color: var(--secondary-text-color);
      }

      .interval {
        margin-left: 6px;
        font-size: 12px;
        color: var(--secondary-text-color);
      }

      .unlock {
        margin: 4px 0 0;
        padding-left: 18px;
        font-size: 12px;
        color: var(--secondary-text-color);
      }

      .legend {
        display: flex;
        flex-wrap: wrap;
        gap: 16px;
        margin-top: 12px;
        font-size: 12px;
        color: var(--secondary-text-color);
      }

      @media (max-width: 600px) {
        .cmp,
        .compare-toggle,
        .legend {
          display: none;
        }
      }
    `]}};e([he({attribute:!1})],rs.prototype,"hass",void 0),e([he()],rs.prototype,"entryId",void 0),e([_e()],rs.prototype,"_overview",void 0),e([_e()],rs.prototype,"_loading",void 0),e([_e()],rs.prototype,"_error",void 0),e([_e()],rs.prototype,"_compareAll",void 0),rs=e([we("hm-feature-overview")],rs);var ns=Object.freeze({__proto__:null,get HmFeatureOverview(){return rs},comparisonColumns:ss,groupFeatures:as});let os=class extends oe{constructor(){super(...arguments),this.entryId="",this.filterDevice="",this.editable=!0,this._entries=[],this._total=0,this._loading=!0,this._error="",this._expandedEntries=new Set,this._schemaCache=new Map,this._schemaLoading=new Set}updated(e){(e.has("entryId")||e.has("filterDevice"))&&this.entryId&&this._fetchHistory()}async _fetchHistory(){this._loading=!0,this._error="";try{const e=await async function(e,t,i="",s=50){return e.callWS({type:"homematicip_local/config/get_change_history",entry_id:t,channel_address:i,limit:s})}(this.hass,this.entryId,this.filterDevice);this._entries=e.entries,this._total=e.total}catch(e){this._error=Ee(e)}finally{this._loading=!1}}_l(e,t){return Bt(this.hass,e,t)}_handleBack(){this.dispatchEvent(new CustomEvent("back",{bubbles:!0,composed:!0}))}_getSchemaCacheKey(e){return`${e.interface_id}|${e.channel_address}|${e.paramset_key}`}async _ensureSchema(e){const t=this._getSchemaCacheKey(e);if(!this._schemaCache.has(t)&&!this._schemaLoading.has(t)){this._schemaLoading.add(t);try{const i=await Te(this.hass,e.entry_id,e.interface_id,e.channel_address,"",e.paramset_key);this._schemaCache.set(t,i)}catch{this._schemaCache.set(t,null)}finally{this._schemaLoading.delete(t),this.requestUpdate()}}}_findParam(e,t){const i=this._schemaCache.get(this._getSchemaCacheKey(e));if(i)for(const e of i.sections){const i=e.parameters.find(e=>e.id===t);if(i)return i}}_formatValue(e,t,i){const s=this._findParam(e,t);return s?ii(this.hass,s,i):String(i??"")}_getParamLabel(e,t){const i=this._findParam(e,t);return i?.label??t}_toggleEntry(e,t){const i=new Set(this._expandedEntries);i.has(e)?i.delete(e):(i.add(e),t&&this._ensureSchema(t)),this._expandedEntries=i}async _handleClear(){if(await Zt(0,{title:this._l("change_history.clear_confirm_title"),text:this._l("change_history.clear_confirm_text"),confirmText:this._l("change_history.clear"),dismissText:this._l("common.cancel"),destructive:!0}))try{const e=await async function(e,t){return e.callWS({type:"homematicip_local/config/clear_change_history",entry_id:t})}(this.hass,this.entryId);e.success&&(qt(this,{message:this._l("change_history.clear_success",{count:e.cleared})}),this._entries=[],this._total=0)}catch{qt(this,{message:this._l("change_history.clear_failed")})}}_formatTimestamp(e){try{return new Date(e).toLocaleString(this.hass.config.language||"en")}catch{return e}}_getSourceLabel(e){switch(e){case"manual":return this._l("change_history.source_manual");case"import":return this._l("change_history.source_import");case"copy":return this._l("change_history.source_copy");default:return e}}_getSourceBadgeHint(e){switch(e){case"manual":return this._l("change_history.source_manual_hint");case"import":return this._l("change_history.source_import_hint");case"copy":return this._l("change_history.source_copy_hint");default:return""}}render(){return O`
      <ha-icon-button
        class="back-button"
        .path=${"M20,11V13H8L13.5,18.5L12.08,19.92L4.16,12L12.08,4.08L13.5,5.5L8,11H20Z"}
        @click=${this._handleBack}
        .label=${this._l("common.back")}
      ></ha-icon-button>

      <div class="history-header-bar">
        <h2>${this._l("change_history.title")}</h2>
      </div>

      ${this._loading?O`<div class="loading">${this._l("common.loading")}</div>`:this._error?O`<div class="error">
              ${this._error}
              <br />
              <ha-button outlined @click=${this._fetchHistory}>
                ${this._l("common.retry")}
              </ha-button>
            </div>`:0===this._entries.length?O`<div class="empty-state">
                <ha-icon class="empty-icon" .icon=${"mdi:history"}></ha-icon>
                <div class="empty-message">${this._l("change_history.empty")}</div>
              </div>`:this._renderEntries()}
      ${!this._loading&&this._entries.length>0&&this.editable?O`
            <div class="action-bar">
              <ha-button class="destructive" @click=${this._handleClear}>
                ${this._l("change_history.clear")}
              </ha-button>
            </div>
          `:j}
    `}_renderEntries(){return O`
      <div class="history-list">
        ${this._entries.map((e,t)=>{const i=`${e.timestamp}-${t}`,s=this._expandedEntries.has(i),a=Object.keys(e.changes).length;return O`
            <div class="history-entry">
              <div
                class="history-entry-header"
                role="button"
                tabindex="0"
                aria-expanded=${s}
                @click=${()=>this._toggleEntry(i,e)}
                @keydown=${t=>{"Enter"!==t.key&&" "!==t.key||(t.preventDefault(),this._toggleEntry(i,e))}}
              >
                <div class="history-entry-info">
                  <div class="history-entry-time">${this._formatTimestamp(e.timestamp)}</div>
                  <div class="history-entry-device">
                    ${e.device_name} (${e.device_model}) — ${e.channel_address}
                  </div>
                  <div class="history-entry-meta">
                    ${this._l("change_history.parameters_changed",{count:a})}
                  </div>
                </div>
                <div class="history-entry-badges">
                  <span class="source-badge" title="${this._getSourceBadgeHint(e.source)}"
                    >${this._getSourceLabel(e.source)}</span
                  >
                  <ha-icon
                    class="expand-icon"
                    .icon=${s?"mdi:chevron-down":"mdi:chevron-right"}
                  ></ha-icon>
                </div>
              </div>
              ${s?O`
                    <div class="history-details">
                      ${Object.entries(e.changes).map(([t,i])=>O`
                          <div class="change-row">
                            <span class="change-param">${this._getParamLabel(e,t)}</span>
                            <span class="change-values">
                              <span class="change-old"
                                >${this._formatValue(e,t,i.old)}</span
                              >
                              <ha-icon class="change-arrow" .icon=${"mdi:arrow-right"}></ha-icon>
                              <span class="change-new"
                                >${this._formatValue(e,t,i.new)}</span
                              >
                            </span>
                          </div>
                        `)}
                    </div>
                  `:j}
            </div>
          `})}
      </div>
    `}static{this.styles=[Se,n`
      .history-header-bar {
        margin-bottom: 16px;
      }

      .history-header-bar h2 {
        margin: 8px 0;
        font-size: 20px;
        font-weight: 400;
      }

      .history-list {
        display: flex;
        flex-direction: column;
        gap: 8px;
      }

      .history-entry {
        border: 1px solid var(--divider-color, #e0e0e0);
        border-radius: 8px;
        overflow: hidden;
      }

      .history-entry-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 16px;
        background: var(--secondary-background-color, #fafafa);
        cursor: pointer;
      }

      .history-entry-header:hover,
      .history-entry-header:focus-visible {
        background: var(--primary-background-color);
      }

      .history-entry-header:focus-visible {
        outline: 2px solid var(--primary-color, #03a9f4);
        outline-offset: -2px;
      }

      .history-entry-info {
        flex: 1;
        min-width: 0;
      }

      .history-entry-time {
        font-size: 13px;
        color: var(--secondary-text-color);
      }

      .history-entry-device {
        font-size: 14px;
        font-weight: 500;
        margin-top: 2px;
      }

      .history-entry-meta {
        font-size: 12px;
        color: var(--secondary-text-color);
        margin-top: 2px;
      }

      .history-entry-badges {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-left: 12px;
        flex-shrink: 0;
      }

      .source-badge {
        font-size: 11px;
        padding: 2px 8px;
        border-radius: 12px;
        background: var(--primary-color, #03a9f4);
        color: #fff;
        text-transform: uppercase;
      }

      .expand-icon {
        --ha-icon-display-size: 18px;
        color: var(--secondary-text-color);
      }

      .history-details {
        padding: 8px 16px 12px;
        border-top: 1px solid var(--divider-color, #e0e0e0);
        animation: slideDown 0.15s ease-out;
      }

      @keyframes slideDown {
        from {
          opacity: 0;
          max-height: 0;
        }
        to {
          opacity: 1;
          max-height: 500px;
        }
      }

      .change-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 4px 0;
        font-size: 13px;
      }

      .change-param {
        font-weight: 500;
        margin-right: 12px;
      }

      .change-values {
        display: flex;
        align-items: center;
        gap: 6px;
      }

      .change-old {
        color: var(--error-color, #db4437);
        text-decoration: line-through;
        opacity: 0.8;
        font-size: 12px;
      }

      .change-new {
        color: var(--success-color, #4caf50);
        font-weight: 600;
      }

      .empty-icon {
        --ha-icon-display-size: 48px;
        color: var(--secondary-text-color);
        opacity: 0.5;
        margin-bottom: 12px;
      }

      .empty-message {
        font-size: 16px;
      }

      .destructive {
        --ha-button-color: var(--error-color, #db4437);
      }

      .change-arrow {
        --ha-icon-display-size: 18px;
        color: var(--secondary-text-color);
      }

      @media (max-width: 600px) {
        .history-entry-header {
          flex-direction: column;
          align-items: flex-start;
          gap: 8px;
        }

        .history-entry-badges {
          margin-left: 0;
        }

        .change-row {
          flex-direction: column;
          align-items: flex-start;
          gap: 2px;
        }
      }
    `]}};e([he({attribute:!1})],os.prototype,"hass",void 0),e([he()],os.prototype,"entryId",void 0),e([he()],os.prototype,"filterDevice",void 0),e([he({type:Boolean})],os.prototype,"editable",void 0),e([_e()],os.prototype,"_entries",void 0),e([_e()],os.prototype,"_total",void 0),e([_e()],os.prototype,"_loading",void 0),e([_e()],os.prototype,"_error",void 0),e([_e()],os.prototype,"_expandedEntries",void 0),os=e([we("hm-change-history")],os);var ls=Object.freeze({__proto__:null,get HmChangeHistory(){return os}});export{Hi as HomematicConfigPanel};
