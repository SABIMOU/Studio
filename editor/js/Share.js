import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';

/**
 * Envoie la scène au serveur (editor/backend) et affiche le QR code qui l'ouvre sur un téléphone.
 */
async function shareScene( scene, animations = [] ) {

	const glb = await new GLTFExporter().parseAsync( scene, { binary: true, animations } );

	const formData = new FormData();
	formData.append( 'file', new Blob( [ glb ], { type: 'model/gltf-binary' } ), 'scene.glb' );

	const response = await fetch( '/api/models', { method: 'POST', body: formData } );
	const data = await response.json().catch( () => ( {} ) );

	if ( ! response.ok ) {

		throw new Error( data.detail || `Le serveur de partage ne répond pas (HTTP ${ response.status }).` );

	}

	showQRCode( data );

}

function showQRCode( { viewer_url: viewerUrl, qr_code_url: qrCodeUrl } ) {

	document.getElementById( 'share-dialog' )?.remove();

	const dialog = document.createElement( 'dialog' );
	dialog.id = 'share-dialog';
	dialog.style.cssText = 'border:0;border-radius:8px;padding:20px;text-align:center;font-family:sans-serif;color:#222;background:#fff';

	const title = document.createElement( 'p' );
	title.textContent = 'Scanne pour voir la scène sur ton téléphone';

	const image = document.createElement( 'img' );
	image.src = qrCodeUrl;
	image.alt = 'QR code de la scène';
	image.width = image.height = 220;

	const link = document.createElement( 'a' );
	link.href = viewerUrl;
	link.target = '_blank';
	link.rel = 'noopener';
	link.textContent = 'Ouvrir ici';
	link.style.cssText = 'display:block;margin:12px;color:#0366d6';

	const close = document.createElement( 'button' );
	close.textContent = 'Fermer';
	close.addEventListener( 'click', () => dialog.close() );

	dialog.addEventListener( 'close', () => dialog.remove() );
	dialog.append( title, image, link, close );
	document.body.appendChild( dialog );
	dialog.showModal();

}

export { shareScene };
