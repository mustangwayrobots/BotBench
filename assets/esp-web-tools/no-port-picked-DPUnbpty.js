/* Changed for BotBench: the help text is about this board. Original: ESP Web Tools 10.5.2, Apache-2.0. */
import{G as t,a as o,_ as i,t as n,i as l,x as a}from"./styles-BiOOVrm2.js";let r=class extends l{render(){return a`
      <ew-dialog open @closed=${this._handleClose}>
        <div slot="headline">No port selected</div>
        <div slot="content">
          <div>
            Didn't see your board in the list? Try these, one at a time:
          </div>
          <ol>
            <li>
              Check the socket. Use the one marked <b>USB</b> on the ESP32, not
              <b>CHARGE</b>.
            </li>
            <li>Try another USB cable. Some cables only charge.</li>
            <li>
              Unplug the board. Hold down <b>Button 1</b> while you plug it back
              in, then let go and try again. After it installs, press
              <b>RESET</b> once.
            </li>
          </ol>
          <div style="margin-top: 1em">Still not listed? Ask a club helper.</div>
        </div>
        <div slot="actions">
          ${this.doTryAgain?a`
                  <ew-text-button @click=${this.close}>Cancel</ew-text-button>
                  <ew-text-button @click=${this.tryAgain}>
                    Try Again
                  </ew-text-button>
                `:a`
                  <ew-text-button @click=${this.close}>Close</ew-text-button>
                `}
        </div>
      </ew-dialog>
    `}tryAgain(){var e;this.close(),null===(e=this.doTryAgain)||void 0===e||e.call(this)}close(){this.shadowRoot.querySelector("ew-dialog").close()}async _handleClose(){this.parentNode.removeChild(this)}};r.styles=[t,o`
      li + li,
      li > ul {
        margin-top: 8px;
      }
      ul,
      ol {
        margin-bottom: 0;
        padding-left: 1.5em;
      }
      li code.block {
        display: block;
        margin: 0.5em 0;
      }
    `],r=i([n("ewt-no-port-picked-dialog")],r);const d=async e=>{const t=document.createElement("ewt-no-port-picked-dialog");return t.doTryAgain=e,document.body.append(t),!0};export{d as openNoPortPickedDialog};
